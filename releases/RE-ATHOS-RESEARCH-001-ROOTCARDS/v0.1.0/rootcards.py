"""Abstract factorized polynomial classroom root multiplicity and interval arithmetic."""
import argparse,hashlib,io,json,re,sys,zipfile
from fractions import Fraction as F
from pathlib import Path
from upstream.rootwitness import count,n
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="athos.rootcards.lesson.v1"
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
def ident(v):return type(v) is str and re.fullmatch("[a-z][a-z0-9-]{0,31}",v) is not None
def number(v):
    x=n(v)
    if abs(x.numerator)>32 or x.denominator>8:raise ValueError("classroom rational bound: absolute numerator <=32, denominator <=8")
    return x
def read(p,limit):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError("file too large")
    return b
def evaluate(raw):
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title factors intervals")
    title=o["title"]
    if o["schema"]!=SCHEMA or type(title) is not str or not 1<=len(title)<=120 or title!=title.strip() or not title.isprintable():raise ValueError("invalid lesson")
    if type(o["factors"]) is not list or not 1<=len(o["factors"])<=6 or type(o["intervals"]) is not list or not 1<=len(o["intervals"])<=16:raise ValueError("1–6 factors and 1–16 intervals")
    factors={};degree=0;p=[F(1)]
    for f in o["factors"]:
        fields(f,"root multiplicity");x=number(f["root"]);m=f["multiplicity"]
        if x in factors or type(m) is not int or not 1<=m<=6 or degree+m>6:raise ValueError("distinct roots and total degree 1–6 required")
        factors[x]=m;degree+=m
        for _ in range(m):
            q=[F(0)]*(len(p)+1)
            for i,a in enumerate(p):q[i]-=x*a;q[i+1]+=a
            p=q
    coeff=list(map(str,p));rows=[];seen=set()
    for item in o["intervals"]:
        fields(item,"id bounds")
        k=item["id"];v=item["bounds"]
        if not ident(k) or k in seen or type(v) is not list or len(v)!=2:raise ValueError("unique bounded interval required")
        seen.add(k);a,b=map(number,v)
        if a>=b:raise ValueError("ordered separate endpoints required")
        parts={"left":[],"interior":[],"right":[],"outside":[]}
        for x,m in sorted(factors.items()):parts["left" if x==a else "right" if x==b else "interior" if a<x<b else "outside"].append({"root":str(x),"multiplicity":m})
        inside=parts["interior"];native=None
        if not parts["left"] and not parts["right"]:
            native=count({"coefficients":coeff,"interval":list(map(str,(a,b)))})
            if native["distinct_roots"]!=len(inside):raise ArithmeticError("native distinct count differs from authored factors")
        rows.append({"id":k,"bounds":list(map(str,(a,b))),"groups":parts,"distinct_interior":len(inside),"multiplicity_interior":sum(x["multiplicity"] for x in inside),"native_status":"endpoint-held" if native is None else "checked","native":native})
    return {"schema":"athos.rootcards.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"degree":degree,"monic_coefficients":coeff,"intervals":rows}
def bundle(raw):
    r=evaluate(raw);o=json.loads(raw);q=["# "+r["title"],CREDIT,"","Expand the declared monic factors. For each interval, distinguish distinct roots, their multiplicities, and endpoint roots."]
    q += [str(x["root"])+" multiplicity "+str(x["multiplicity"]) for x in o["factors"]]
    a=["# "+r["title"]+" — answer key",CREDIT,"","Expanded monic coefficients: "+str(r["monic_coefficients"])]
    for row in r["intervals"]:
        q.append(row["id"]+" "+str(row["bounds"])+": interior distinct ____; interior multiplicity ____; endpoints ____")
        a.append(row["id"]+": distinct interior "+str(row["distinct_interior"])+", multiplicity interior "+str(row["multiplicity_interior"])+", groups "+str(row["groups"])+", native "+row["native_status"])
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
        print("RootCards:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
