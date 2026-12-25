"""Abstract classroom polynomial basis expansion and integral-square identity."""
import argparse,hashlib,io,json,re,sys,zipfile
from pathlib import Path
from fractions import Fraction as F
from upstream.orthogonalwitness import audit,n
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="athos.polynomialnorms.lesson.v1"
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
    fields(o,"schema title interval polynomials")
    title=o["title"]
    if o["schema"]!=SCHEMA or type(title) is not str or not 1<=len(title)<=120 or title!=title.strip() or not title.isprintable():raise ValueError("invalid lesson")
    if type(o["interval"]) is not list or len(o["interval"])!=2:raise ValueError("two rational endpoints required")
    a,b=map(n,o["interval"])
    if a>=b:raise ValueError("interval must have positive length")
    if type(o["polynomials"]) is not list or not 1<=len(o["polynomials"])<=16:raise ValueError("1–16 polynomials required")
    inputs=[];ids=set()
    for p in o["polynomials"]:
        fields(p,"id coefficients");k=p["id"];c=p["coefficients"]
        if type(k) is not str or not re.fullmatch("[a-z][a-z0-9-]{0,39}",k) or k in ids:raise ValueError("unique polynomial ID required")
        ids.add(k)
        if type(c) is not list or not 1<=len(c)<=7:raise ValueError("1–7 ascending rational coefficients")
        coeff=list(map(n,c))
        if len(coeff)>1 and coeff[-1]==0:raise ValueError("omit trailing zero coefficients")
        inputs.append((k,coeff))
    degree=max(len(c)-1 for _,c in inputs)
    native=audit({"interval":o["interval"],"max_degree":degree})
    basis=[list(map(F,p["coefficients"])) for p in native["basis"]];norms=[F(p["integral_square"]) for p in native["basis"]]
    moments=[(b**j-a**j)/j for j in range(1,2*degree+2)]
    def dot(p,q):return sum((x*y*moments[i+j] for i,x in enumerate(p) for j,y in enumerate(q)),F(0))
    gram=[[dot(p,q) for q in basis] for p in basis]
    if any(gram[i][j]!=(norms[i] if i==j else 0) for i in range(len(basis)) for j in range(len(basis))):raise ArithmeticError("basis norm mismatch")
    rows=[]
    for k,c in inputs:
        residual=c+[F(0)]*(degree+1-len(c));weights=[F(0)]*(degree+1)
        for j in range(degree,-1,-1):
            w=residual[j];weights[j]=w
            for i,v in enumerate(basis[j]):residual[i]-=w*v
        if any(residual):raise ArithmeticError("expansion residual nonzero")
        recon=[sum((weights[j]*basis[j][i] for j in range(i,degree+1)),F(0)) for i in range(degree+1)]
        direct=dot(c,c);parts=[w*w*v for w,v in zip(weights,norms)]
        if sum(parts,F(0))!=direct or recon!=c+[F(0)]*(degree+1-len(c)):raise ArithmeticError("norm or coefficient identity failed")
        rows.append({"id":k,"monomial_coefficients":list(map(str,c)),"basis_coefficients":list(map(str,weights)),"reconstructed_coefficients":list(map(str,recon)),"norm_contributions":list(map(str,parts)),"integral_square_direct":str(direct),"integral_square_basis":str(sum(parts,F(0)))})
    return {"schema":"athos.polynomialnorms.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"interval":list(map(str,(a,b))),"native_basis":native["basis"],"gram_matrix":[list(map(str,row)) for row in gram],"polynomials":rows}
def bundle(raw):
    r=evaluate(raw);q=["# "+r["title"],CREDIT,"","Expand each invented polynomial into the stated monic orthogonal basis and verify its squared-integral identity."];a=["# "+r["title"]+" — answer key",CREDIT,""]
    for row in r["native_basis"]:q.append(f"Basis degree {row['degree']}: {row['coefficients']}, squared integral {row['integral_square']}")
    for row in r["polynomials"]:
        q += ["",f"{row['id']}: monomial {row['monomial_coefficients']}", "Basis coefficients ______; squared integral ______"]
        a += ["",f"{row['id']}: basis {row['basis_coefficients']}; squared integral {row['integral_square_direct']}; contributions {row['norm_contributions']}"]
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
        print("PolynomialNorms:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
