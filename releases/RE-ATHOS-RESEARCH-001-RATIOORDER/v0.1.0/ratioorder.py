"""Abstract classroom cross-ratio order comparison, no applied geometry."""
import argparse,hashlib,io,itertools,json,re,sys,zipfile
from pathlib import Path
from fractions import Fraction as F
from upstream.crossratiowitness import ratio
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="athos.ratioorder.lesson.v1"
MAX_PACKET=8*1024*1024
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,indent=2)+"\n").encode()
def pairs(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def fields(o,keys):
    if type(o) is not dict or set(o)!=set(keys.split()):raise ValueError("unexpected fields")
def read(p,limit):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError("file too large")
    return b
def evaluate(raw):
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title cases")
    title=o["title"]
    if o["schema"]!=SCHEMA or type(title) is not str or not 1<=len(title)<=120 or title!=title.strip() or not title.isprintable():raise ValueError("invalid lesson")
    if type(o["cases"]) is not list or not 1<=len(o["cases"])<=16:raise ValueError("1–16 quartets required")
    result=[];ids=set()
    for c in o["cases"]:
        fields(c,"id points")
        k=c["id"];q=c["points"]
        if type(k) is not str or not re.fullmatch("[a-z][a-z0-9-]{0,39}",k) or k in ids:raise ValueError("unique case ID required")
        ids.add(k);base=ratio(q)
        if base in (0,1):raise ArithmeticError("distinct quartet ratio cannot equal 0 or 1")
        expected={base,1/base,1-base,1/(1-base),base/(base-1),(base-1)/base}
        # Each permutation is labeled by the four original coordinate slots, not new coordinates.
        groups={}
        for order in itertools.permutations(range(4)):
            r=ratio([q[i] for i in order]);groups.setdefault(r,[]).append("".join("abcd"[i] for i in order))
        if set(groups)!=expected or sum(map(len,groups.values()))!=24:raise ArithmeticError("exact permutation identity mismatch")
        result.append({"id":k,"points":q,"base_ratio":str(base),"distinct_ratio_count":len(groups),"groups":[{"ratio":str(r),"count":len(groups[r]),"orders":groups[r]} for r in sorted(groups)]})
    return {"schema":"athos.ratioorder.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"cases":result}
def bundle(raw):
    r=evaluate(raw);q=["# "+r["title"],CREDIT,"","Use the four original slot labels a,b,c,d. Compute the base ratio, then group all 24 reorderings by equal ratio."];a=["# "+r["title"]+" — answer key",CREDIT,""]
    for c in r["cases"]:
        q+=["",f"{c['id']}: {c['points']}","Base ratio ______; distinct values ______"]
        q+=[" | ".join("".join(z)+"=____" for z in group) for group in [list(itertools.permutations("abcd"))[i:i+4] for i in range(0,24,4)]]
        a+=["",f"{c['id']}: base {c['base_ratio']}; distinct {c['distinct_ratio_count']}"]
        a += [f"{g['ratio']} ({g['count']}): "+", ".join(g["orders"]) for g in c["groups"]]
    files={"lesson.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
    files["manifest.json"]=enc({"files":{k:sha(v) for k,v in sorted(files.items())}})
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for k,v in sorted(files.items()):
            i=zipfile.ZipInfo(k,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    b=out.getvalue()
    if len(b)>MAX_PACKET:raise ValueError("packet exceeds shared 8 MiB bound")
    return b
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
        print("RatioOrder:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
