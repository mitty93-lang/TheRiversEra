import csv,json,re,sqlite3,shutil,subprocess,sys,tempfile,urllib.request,urllib.parse,urllib.error,zipfile
from pathlib import Path
from studio import sha,enc,parse,render
with tempfile.TemporaryDirectory() as t:
    d=Path(t);db=d/"db";a=d/"args.json";fixture=Path("legacy/EXAMPLE.epub");source=sha(fixture.read_bytes())
    def cli(ax,x,status=0):
        a.write_bytes(enc(x));p=subprocess.run([sys.executable,"-B","studio.py","--db",str(db),"action",ax,str(a)],capture_output=True,text=True)
        assert p.returncode==status,(p.stdout,p.stderr)
        if status:assert not p.stdout and "Traceback" not in p.stderr
        else:return parse(p.stdout)
    original={"collection":"demo","file":str(fixture),"expected_sha256":source}
    bad=Path("legacy/INVALID.epub")
    cli("import_epub",{**original,"file":str(bad),"expected_sha256":sha(bad.read_bytes())},2)
    original_report=cli("import_epub",original)
    assert original_report["report"]==parse(Path("legacy/EXAMPLE-RESULT.json").read_bytes())
    # Change only the spine of a first-party synthetic EPUB; preserve repeated occurrence explicitly.
    revision=d/"revision.epub"
    with zipfile.ZipFile(fixture) as z,zipfile.ZipFile(revision,"w") as out:
        for info in z.infolist():
            b=z.read(info)
            if info.filename=="OPS/content.opf":b=b.replace(b'<spine><itemref idref="c0"/><itemref idref="c1"/><itemref idref="c2"/></spine>',b'<spine><itemref idref="c2"/><itemref idref="c1"/><itemref idref="c2"/></spine>')
            out.writestr(info,b)
    second=cli("import_epub",{**original,"file":str(revision),"expected_sha256":sha(revision.read_bytes()),"parent":1})
    assert second["report"]["reading_order"]==["Text/last.xhtml","Text/space chapter.xhtml","Text/last.xhtml"]
    comp=cli("compare",{"collection":"demo","before":1,"after":2,"before_file":str(fixture),"after_file":str(revision)})
    assert comp["positions"]==[{"position":1,"before":"Text/first.xhtml","after":"Text/last.xhtml"}]
    args={"collection":"demo","version":2,"file":str(revision)}
    m={**args,"position":1,"status":"checked","note":"Demo path reviewed","expected_revision":0}
    cli("mark",{**m,"position":True},2);cli("mark",{**m,"file":str(fixture)},2);cli("mark",m);cli("mark",m,2)
    review=cli("review",args);assert len(review["history"])==1
    assert review["history"][0]["position"]==1 # repeated path's third occurrence is not implicitly checked
    exp={**args,"expected_history_sha256":review["history_sha256"],"output":str(d/"review.zip")}
    cli("export",exp)
    cli("export",{**exp,"output":str(d/"copy.zip")});assert (d/"review.zip").read_bytes()==(d/"copy.zip").read_bytes()
    cli("export",exp,2)
    def verify(f,epub,pin,status):
        p=subprocess.run([sys.executable,"-B","studio.py","verify",str(f),str(epub),pin],capture_output=True,text=True);assert p.returncode==status and "Traceback" not in p.stderr
    verify(d/"review.zip",revision,sha(revision.read_bytes()),0)
    verify(d/"review.zip",fixture,source,2)
    with zipfile.ZipFile(d/"review.zip") as z:
        assert sorted(z.namelist())==["SHA256SUMS","report.html","review.json"]
        fs={k:z.read(k) for k in z.namelist()}
        assert b"<body><p>" not in fs["review.json"] and b"unmarked" in fs["report.html"]
    body=parse(fs["review.json"]);body["record"]["history"][0]["revision"]=2;body["record"]["history_sha256"]=sha(enc(body["record"]["history"]));fs["review.json"]=enc(body);fs["report.html"]=render(body);fs["SHA256SUMS"]="".join(f"{sha(fs[k])}  {k}\n" for k in ["report.html","review.json"]).encode()
    malformed=d/"bad.zip"
    with zipfile.ZipFile(malformed,"w") as z:
        for k,b in fs.items():z.writestr(k,b)
    verify(malformed,revision,sha(revision.read_bytes()),2)
    proc=subprocess.Popen([sys.executable,"-O","-B","studio.py","--db",str(db),"serve","--port","0"],stdout=subprocess.PIPE,text=True)
    try:
        url=proc.stdout.readline().strip();page=urllib.request.urlopen(url).read().decode();token=re.search('name=token value="([^"]+)"',page)[1]
        def post(token,body,status):
            q=urllib.request.Request(url,data=urllib.parse.urlencode(dict(action="mark",args=body,token=token)).encode(),headers={"Origin":url})
            try:
                with urllib.request.urlopen(q) as r:assert r.status==status
            except urllib.error.HTTPError as ex:assert ex.code==status and ex.read()==b"Request held"
        m2={**m,"position":3,"status":"deferred"}
        post("bad",json.dumps(m2),400)
        post(token,json.dumps(m2)[:-1]+',"position":1}',400)
        post(token,json.dumps(m2),200)
    finally:proc.terminate();proc.wait(5)
    assert len(cli("review",args)["history"])==2
    cli("export",{**exp,"output":str(d/"stale.zip")},2)
    # Establish an actual second committed revision at the same occurrence.
    cli("mark",{**m,"expected_revision":1,"status":"needs_review"})
    intact=db
    intact_review=cli("review",args)
    assert [x["revision"] for x in intact_review["history"] if x["position"]==1]==[1,2]
    # Corrupt only disposable database copies; every action should hold before writing.
    corruptions=[
        ("removed_latest","DELETE FROM reviews WHERE v=2 AND position=1 AND revision=2"),
        ("invalid_parent","UPDATE docs SET parent=99 WHERE v=1"),
        ("removed_version","DELETE FROM docs WHERE v=1"),
        ("orphan","INSERT INTO reviews VALUES('lost',3,1,1,'checked','synthetic')"),
        ("removed_pin","DELETE FROM integrity"),
        ("old_schema","DROP TABLE integrity"),
        ("changed_note","UPDATE reviews SET note='changed' WHERE revision=2"),
    ]
    for label,sql in corruptions:
        db=d/(label+".sqlite");shutil.copyfile(intact,db)
        with sqlite3.connect(db) as c:c.execute(sql)
        before=sha(db.read_bytes())
        cli("list",{},2);cli("review",args,2);cli("mark",{**m,"expected_revision":1},2)
        cli("export",{**exp,"output":str(d/(label+".zip"))},2)
        cli("import_epub",{**original,"collection":"new"},2)
        assert sha(db.read_bytes())==before and not (d/(label+".zip")).exists()
    db=d/"empty-existing.sqlite";db.touch();cli("list",{},2)
    db=intact
    assert cli("review",args)==intact_review
    assert sha(fixture.read_bytes())==source
print("PASS native pinned original EPUB structure, explicit repeated occurrence, exact version difference, metadata-only packet independent source replay, scoped local marks and hostile rehashed history, CLI and optimized HTTP, restart and unchanged source")
