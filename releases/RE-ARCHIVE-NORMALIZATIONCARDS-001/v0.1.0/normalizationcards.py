"""Fictional classroom Unicode canonical-composition text cards."""
import argparse,hashlib,io,itertools,json,re,sys,unicodedata as u,zipfile
from pathlib import Path
from upstream.nfcinventory import audit
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="rivers.normalizationcards.lesson.v1"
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
def text(v,limit):
    if type(v) is not str or not 1<=len(v)<=limit or not v.isprintable() or v!=v.strip():raise ValueError("invalid classroom text")
    return v
def read(p,limit):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError("file too large")
    return b
def points(x):return ["U+"+format(ord(c),"04X") for c in x]
def evaluate(raw):
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title cards")
    if o["schema"]!=SCHEMA:raise ValueError("invalid schema")
    title=text(o["title"],120)
    if type(o["cards"]) is not list or not 2<=len(o["cards"])<=32:raise ValueError("2–32 fictional text cards")
    seen=set();rows=[];names=[]
    for c in o["cards"]:
        fields(c,"id text")
        k=c["id"];v=text(c["text"],40)
        if type(k) is not str or not re.fullmatch("[a-z][a-z0-9-]{0,31}",k) or k in seen:raise ValueError("unique card ID required")
        if "/" in v or "\\" in v or ":" in v:raise ValueError("plain invented text only; no paths")
        seen.add(k);names.append(v);n=u.normalize("NFC",v)
        rows.append({"id":k,"literal":v,"nfc":n,"literal_codepoints":points(v),"nfc_codepoints":points(n),"literal_utf8_bytes":len(v.encode()),"nfc_utf8_bytes":len(n.encode()),"changed":v!=n})
    native=audit(enc(names))
    comparisons=[];totals={"exact":0,"canonical-only":0,"distinct":0}
    for a,b in itertools.combinations(rows,2):
        mode="exact" if a["literal"]==b["literal"] else "canonical-only" if a["nfc"]==b["nfc"] else "distinct"
        totals[mode]+=1;comparisons.append({"left":a["id"],"right":b["id"],"relation":mode})
    # Independently reconcile native groups against card labels, not actual filenames.
    cg={tuple(x["row"] for x in v["entries"]):v["nfc"] for v in native["canonical_collisions"]}
    eg={tuple(x["row"] for x in v["entries"]):v["nfc"] for v in native["exact_duplicate_groups"]}
    by={}
    for i,row in enumerate(rows,1):by.setdefault(row["nfc"],[]).append((i,row["literal"]))
    wantc={tuple(i for i,_ in vals):k for k,vals in by.items() if len({v for _,v in vals})>1}
    wante={tuple(i for i,_ in vals):k for k,vals in by.items() if len({v for _,v in vals})<len(vals)}
    if cg!=wantc or eg!=wante or native["normalized_changes"]!=sum(r["changed"] for r in rows):raise ArithmeticError("native canonical group mismatch")
    return {"schema":"rivers.normalizationcards.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"unicode_version":u.unidata_version,"cards":rows,"pair_counts":totals,"pairs":comparisons,"native":native}
def bundle(raw):
    r=evaluate(raw);q=["# "+r["title"],CREDIT,"","Invented text cards. Compare exact sequences and canonical NFC relations; fill in the composed code points."]
    a=["# "+r["title"]+" — answer key",CREDIT,""]
    for c in r["cards"]:
        q.append(c["id"]+": "+c["literal"]+" | "+", ".join(c["literal_codepoints"])+" | NFC ____")
        a.append(c["id"]+": "+", ".join(c["literal_codepoints"])+" => "+", ".join(c["nfc_codepoints"])+"; byte lengths "+str(c["literal_utf8_bytes"])+" / "+str(c["nfc_utf8_bytes"]))
    q+=["","Pair relations:"]+[x["left"]+" / "+x["right"]+": ____" for x in r["pairs"]]
    a+=["","Pair relations:"]+[x["left"]+" / "+x["right"]+": "+x["relation"] for x in r["pairs"]]
    files={"lesson.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
    files["manifest.json"]=enc({"files":{k:sha(v) for k,v in sorted(files.items())}})
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for k,v in sorted(files.items()):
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
        print("NormalizationCards:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
