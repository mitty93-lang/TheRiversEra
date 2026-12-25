"""Fictional classroom ISBN-style checksum transcription exercises."""
from pathlib import Path
import argparse,hashlib,io,itertools,json,re,sys,zipfile
from upstream.bookidreview import key
ROOT=Path(__file__).resolve().parent
SCHEMA="rivers.bookcode.lesson.v1"
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(o):return (json.dumps(o,sort_keys=True,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii")
def unique(pairs):
    o={}
    for k,v in pairs:
        if k in o:raise ValueError("duplicate field")
        o[k]=v
    return o
def fields(o,keys):
    if type(o) is not dict or set(o)!=set(keys):raise ValueError("unexpected fields")
def solve(mask):
    if type(mask) is not str or not 1<=mask.count("?")<=2:raise ValueError("one or two missing digits required")
    if len(mask)==10 and re.fullmatch(r"[0-9?]{9}[0-9X?]",mask):n=10
    elif len(mask)==13 and re.fullmatch(r"97[89][0-9?]{10}",mask):n=13
    else:raise ValueError("practice token must be compact 10 or 13 characters with fixed 978/979 prefix for 13")
    pos=[i for i,x in enumerate(mask) if x=="?"]
    alphabets=["0123456789X" if n==10 and i==9 else "0123456789" for i in pos];answers=[]
    for fill in itertools.product(*alphabets):
        chars=list(mask)
        for i,v in zip(pos,fill):chars[i]=v
        status,k=key("".join(chars))
        if not status and k is not None:answers.append(list(fill))
    return {"mask":mask,"format_length":n,"positions_one_based":[x+1 for x in pos],"possibility_count":len(answers),"replacement_tuples":answers,"status":"unique" if len(answers)==1 else "ambiguous" if answers else "no solution"}
def build(raw):
    if len(raw)>32768:raise ValueError("source too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("invalid number")))
    fields(o,("schema","cases"))
    if o["schema"]!=SCHEMA or type(o["cases"]) is not list or not 1<=len(o["cases"])<=24:raise ValueError("invalid exercise list")
    cases=[];ids=set()
    for c in o["cases"]:
        fields(c,("id","mask"));i=c["id"]
        if type(i) is not str or not re.fullmatch("case-[a-z][a-z0-9-]{0,29}",i) or i in ids:raise ValueError("invalid/duplicate exercise id")
        ids.add(i);cases.append({"id":i,**solve(c["mask"])})
    report={"schema":"rivers.bookcode.report.v1","credit":CREDIT,"source_sha256":sha(raw),"engine_sha256":sha(Path(__file__).read_bytes()),"bookidreview_sha256":sha((ROOT/"upstream/bookidreview.py").read_bytes()),"cases":cases}
    prompts=["Fictional classroom checksum practice","These are abstract practice tokens, not registered book identifiers.","Replace ? in order; explain whether zero, one, or several tuples satisfy the checksum.",""]
    keys=["Fictional classroom answer key","Replacement tuples only; not issued identifiers.",""]
    for c in cases:
        prompts.append(c["id"]+": "+c["mask"]+" | Positions "+", ".join(map(str,c["positions_one_based"])))
        keys.append(c["id"]+": "+c["status"]+" ("+str(c["possibility_count"])+") | "+("; ".join(" ".join(v) for v in c["replacement_tuples"]) or "none"))
    files={"lesson.json":raw,"worksheet.txt":("\n".join(prompts)+"\n"+CREDIT+"\n").encode(),"answer-key.txt":("\n".join(keys)+"\n"+CREDIT+"\n").encode(),"report.json":canonical(report)}
    files["manifest.json"]=canonical({"files":{k:sha(v) for k,v in sorted(files.items())}})
    f=io.BytesIO()
    with zipfile.ZipFile(f,"w") as z:
        for k,v in sorted(files.items()):
            i=zipfile.ZipInfo(k,(2000,1,1,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return f.getvalue()
def read(path,limit):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:r=f.read(limit+1)
    if len(r)>limit:raise ValueError("file too large")
    return r
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);s=p.add_subparsers(dest="action",required=True)
    q=s.add_parser("build");q.add_argument("lesson");q.add_argument("output")
    q=s.add_parser("verify");q.add_argument("lesson");q.add_argument("packet");q.add_argument("pin")
    a=p.parse_args()
    try:
        b=build(read(a.lesson,32768))
        if a.action=="build":
            p=Path(a.output)
            if p.suffix.lower()!=".zip":raise ValueError("ZIP output required")
            with p.open("xb") as f:f.write(b)
            print(sha(b));return 0
        prior=read(a.packet,1048576)
        if sha(prior)!=a.pin or prior!=b:raise ValueError("packet replay mismatch")
        print("Verified",a.pin);return 0
    except (ValueError,OSError,TypeError,KeyError,RecursionError) as e:
        print("BookCode Studio:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
