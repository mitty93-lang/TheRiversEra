"""Fictional classroom explicit table header association workshop."""
import argparse,hashlib,html,io,json,re,sys,zipfile
from pathlib import Path
from upstream.headermesh import audit
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="rivers.headercards.lesson.v1"
MAX_PACKET=8*1024*1024
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,ensure_ascii=False,indent=2)+"\n").encode()
def pairs(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def fields(o,keys):
    if type(o) is not dict or set(o)!=set(keys.split()):raise ValueError("unexpected fields")
def ident(v):
    return type(v) is str and re.fullmatch("[a-z][a-z0-9-]{0,31}",v) is not None
def text(v,n):
    if type(v) is not str or not 1<=len(v)<=n or not v.isprintable() or v!=v.strip():raise ValueError("invalid classroom text")
    return v
def read(p,limit):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError("file too large")
    return b
def lesson(raw):
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title rows columns cells")
    if o["schema"]!=SCHEMA:raise ValueError("invalid schema")
    text(o["title"],120)
    for k in ("rows","columns"):
        v=o[k]
        if type(v) is not list or not 1<=len(v)<=8:raise ValueError("1–8 row/column headers")
        ids=set()
        for item in v:
            fields(item,"id label")
            if not ident(item["id"]) or item["id"] in ids:raise ValueError("unique header ID required")
            ids.add(item["id"]);text(item["label"],120)
    if type(o["cells"]) is not list or len(o["cells"])!=len(o["rows"]):raise ValueError("rectangular cells required")
    for line in o["cells"]:
        if type(line) is not list or len(line)!=len(o["columns"]):raise ValueError("rectangular cells required")
        for c in line:
            fields(c,"text before after");text(c["text"],120)
            for stage in ("before","after"):
                refs=c[stage]
                if type(refs) is not list or len(refs)>8 or not all(type(x) is str and re.fullmatch("[a-z][a-z0-9-]{0,63}",x) for x in refs):raise ValueError("bounded explicit header tokens")
    return o
def render(o,stage):
    esc=lambda x:html.escape(x,quote=True)
    lines=['<!doctype html><html lang="en"><head><meta charset="utf-8"><title>'+esc(o["title"])+'</title></head><body><main><h1>'+esc(o["title"])+'</h1><table><caption>Fictional invented table</caption><thead><tr><th>Row</th>']
    for c in o["columns"]:lines.append('<th id="col-'+c["id"]+'" scope="col">'+esc(c["label"])+'</th>')
    lines+=['</tr></thead><tbody>']
    for r,line in zip(o["rows"],o["cells"]):
        lines.append('<tr><th id="row-'+r["id"]+'" scope="row">'+esc(r["label"])+'</th>')
        for c in line:
            lines.append('<td headers="'+" ".join(c[stage])+'">'+esc(c["text"])+'</td>')
        lines.append('</tr>')
    lines+=['</tbody></table><p>'+esc(CREDIT)+'</p></main></body></html>']
    return ("\n".join(lines)+"\n").encode()
def evaluate(raw):
    o=lesson(raw);before=render(o,"before");after=render(o,"after")
    native={stage:audit(b.decode("utf-8")) for stage,b in (("before",before),("after",after))}
    valid={"row-"+v["id"] for v in o["rows"]}|{"col-"+v["id"] for v in o["columns"]}
    details=[]
    for i,r in enumerate(o["rows"]):
        for j,c in enumerate(o["columns"]):
            cell=o["cells"][i][j];expected=["row-"+r["id"],"col-"+c["id"]];entry={"row":r["id"],"column":c["id"],"expected":expected}
            for stage in ("before","after"):
                refs=cell[stage];native_record=native[stage]["tables"][0]["checks"][i*len(o["columns"])+j];issues=[]
                if not refs:issues.append("missing_explicit_headers")
                for x in dict.fromkeys(refs):
                    if refs.count(x)>1:issues.append("repeated:"+x)
                    if x not in valid:issues.append("not_same_table_header:"+x)
                if native_record["issues"]!=issues:raise ArithmeticError("native reference mismatch")
                # Classroom contract of one row and one column association, independent of native structural checks.
                entry[stage]={"declared":refs,"structural_issues":issues,"contract_match":len(refs)==2 and set(refs)==set(expected),"missing_expected":[x for x in expected if x not in refs],"unexpected":[x for x in dict.fromkeys(refs) if x not in expected]}
            details.append(entry)
    report={"schema":"rivers.headercards.report.v1","credit":CREDIT,"source_sha256":sha(raw),"native":native,"cells":details,"contract_mismatch_counts":{stage:sum(not x[stage]["contract_match"] for x in details) for stage in ("before","after")}}
    q=["# "+o["title"],CREDIT,"","Compare each data cell's explicit references with its row and column header IDs. Separate broken targets from valid but unexpected associations."]
    a=["# "+o["title"]+" — answer key",CREDIT,"",f"Native issue totals: before {native['before']['issue_count']}, after {native['after']['issue_count']}"]
    for row in details:
        key=row["row"]+"/"+row["column"]
        q.append("- "+key+": expected IDs ____; before relationship ____; after relationship ____")
        a.append("- "+key+": expected "+", ".join(row["expected"])+"; before "+str(row["before"])+"; after "+str(row["after"]))
    files={"lesson.json":raw,"before.html":before,"after.html":after,"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode(),"report.json":enc(report)}
    files["manifest.json"]=enc({"files":{k:sha(v) for k,v in sorted(files.items())}})
    return files
def bundle(raw):
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for k,v in sorted(evaluate(raw).items()):
            i=zipfile.ZipInfo(k,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    packet=out.getvalue()
    if len(packet)>MAX_PACKET:raise ValueError("packet exceeds shared 8 MiB bound")
    return packet
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="cmd",required=True)
    b=s.add_parser("build");b.add_argument("source");b.add_argument("packet",type=Path)
    v=s.add_parser("verify");v.add_argument("source");v.add_argument("packet",type=Path);v.add_argument("pin")
    a=p.parse_args()
    try:
        packet=bundle(read(a.source,65536))
        if a.cmd=="build":
            if a.packet.suffix.lower()!=".zip":raise ValueError("ZIP output required")
            with a.packet.open("xb") as f:f.write(packet)
            print(sha(packet))
        else:
            existing=read(a.packet,MAX_PACKET)
            if sha(existing)!=a.pin or existing!=packet:raise ValueError("exact replay mismatch")
            print("Verified",a.pin)
        return 0
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RecursionError) as e:
        print("HeaderCards:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
