"""ATHOS BandEquation Cards: abstract classroom substitution and exact residual terms."""
import argparse,hashlib,io,json,os,re,sys,tempfile,zipfile
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="9c188849487399b1fcd8b2459fb1ee86d1fb7cd2aa2fd81d1cecf22a61b79009"
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,indent=2)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:
  if k in d:raise ValueError("duplicate JSON field")
  d[k]=v
 return d
def dec(b):return json.loads(b.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite value")))
def fields(x,keys):
 if type(x)is not dict or set(x)!=set(keys.split()):raise ValueError("unexpected fields")
def source():
 d=ROOT/"upstream";m=d/"SHA256SUMS"
 if d.is_symlink() or m.is_symlink() or not m.is_file() or sha(m.read_bytes())!=PIN:raise ValueError("native excerpt manifest mismatch")
 for row in m.read_text().splitlines():
  h,n=row.split("  ",1);p=d/n
  if Path(n).name!=n or p.is_symlink() or not p.is_file() or sha(p.read_bytes())!=h:raise ValueError("native excerpt mismatch")
 f=(d/"residual-fragment.txt").read_bytes()
 if sha(f)!="d33bee24353eb110af87dc3eb8f778114f78c5febcd00170081ea8db75964c42" or f not in Path(__file__).read_bytes():raise ValueError("exact original residual expression mismatch")
def rational(x):
 if type(x)is int and -12<=x<=12:return F(x)
 if type(x)is str and re.fullmatch("-?[0-9]{1,3}(?:/[1-9][0-9]{0,2})?",x):
  z=F(x)
  if -12<=z<=12:return z
 raise ValueError("bounded exact classroom rational required")
def vector(x,n):
 if type(x)is not list or len(x)!=n:raise ValueError("exact vector length required")
 return list(map(rational,x))
def original_residual(l,b,u,y,x):
    M=len(b)
    residual=max(abs(b[i]*x[i]+(l[i-1]*x[i-1] if i else 0)+(u[i]*x[i+1] if i<M-1 else 0)-y[i]) for i in range(M))
    return residual
def analyze(raw):
 source();d=dec(raw);fields(d,"title lower diagonal upper rhs candidates");title=d["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid abstract title")
 if type(d["diagonal"])is not list or not 2<=len(d["diagonal"])<=6:raise ValueError("2–6 abstract equation rows")
 n=len(d["diagonal"]);l,b,u,y=vector(d["lower"],n-1),vector(d["diagonal"],n),vector(d["upper"],n-1),vector(d["rhs"],n)
 if type(d["candidates"])is not list or not 1<=len(d["candidates"])<=4:raise ValueError("1–4 authored vectors")
 results=[];seen=set()
 for c in d["candidates"]:
  fields(c,"id values");i=c["id"]
  if type(i)is not str or not re.fullmatch("card-[0-9]{1,2}",i) or i in seen:raise ValueError("unique abstract card ID")
  x=vector(c["values"],n);seen.add(i);rows=[]
  for j in range(n):
   terms=[l[j-1]*x[j-1] if j else F(0),b[j]*x[j],u[j]*x[j+1] if j<n-1 else F(0)];lhs=sum(terms);delta=lhs-y[j]
   rows.append({"row":j+1,"left_term":str(terms[0]),"middle_term":str(terms[1]),"right_term":str(terms[2]),"left_side":str(lhs),"right_side":str(y[j]),"signed_difference":str(delta),"row_equal":not delta})
  largest=max(abs(F(r["signed_difference"]))for r in rows)
  if largest!=original_residual(l,b,u,y,x):raise ArithmeticError("original residual arithmetic mismatch")
  results.append({"id":i,"values":list(map(str,x)),"rows":rows,"equal_rows":[r["row"]for r in rows if r["row_equal"]],"unequal_rows":[r["row"]for r in rows if not r["row_equal"]],"all_rows_equal":not largest,"max_absolute_difference":str(largest)})
 return {"schema":"bandequation.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"lower":list(map(str,l)),"diagonal":list(map(str,b)),"upper":list(map(str,u)),"rhs":list(map(str,y)),"candidates":results}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Invented signed rational equation rows. Substitute each teacher-declared vector; compare three product terms, sum and declared right side. No unknown solving."]
 for k in ("lower","diagonal","upper","rhs"):q.append(k+": "+json.dumps(r[k]))
 a=["# Answer key: "+r["title"],CREDIT,""]
 for c in r["candidates"]:
  q+=["",c["id"]+": "+json.dumps(c["values"])]
  for row in c["rows"]:q.append(f"Row {row['row']}: left/middle/right terms ____; sum ____; signed difference ____; equal ____")
  a.append(c["id"]+": "+json.dumps(c,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"bandequation.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
 zbuf=io.BytesIO()
 with zipfile.ZipFile(zbuf,"w")as z:
  for k,v in sorted(out.items()):
   i=zipfile.ZipInfo(k,(2020,1,1,0,0,0));i.create_system=3;i.external_attr=0o100600<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 return zbuf.getvalue()
def read(p,limit):
 p=Path(p)
 if p.is_symlink() or not p.is_file():raise ValueError("regular local source required")
 with p.open("rb")as f:b=f.read(limit+1)
 if len(b)>limit:raise ValueError("input bound")
 return b
def write(p,b):
 p=Path(p)
 if p.exists() or p.is_symlink() or not p.parent.is_dir():raise ValueError("fresh output required")
 with tempfile.TemporaryDirectory(dir=p.parent)as d:
  t=Path(d)/"packet";t.write_bytes(b);t.chmod(0o600);os.link(t,p)
def main():
 a=argparse.ArgumentParser(description=__doc__);s=a.add_subparsers(dest="cmd",required=True)
 for k,ns in [("review",["source"]),("build",["source","output"]),("verify",["source","packet"])]:
  p=s.add_parser(k)
  for n in ns:p.add_argument(n)
 z=a.parse_args()
 try:
  raw=read(z.source,16000)
  if z.cmd=="review":print(enc(analyze(raw)).decode(),end="")
  else:
   b=packet(raw)
   if z.cmd=="build":write(z.output,b)
   elif b!=read(z.packet,1000000):raise ValueError("packet differs from source replay")
   print(enc({"sha256":sha(b),"bytes":len(b)}).decode(),end="")
  return 0
 except (ValueError,TypeError,KeyError,ArithmeticError,OSError,RecursionError)as e:a.exit(2,"Held: "+str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
