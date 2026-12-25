"""ShareCards: complete fictional card rows and exact part-to-whole fractions."""
import argparse,hashlib,io,json,os,re,sys,tempfile,zipfile
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="748991167a7db231c250389caf597feb8c0641f1b30ae9af0217b1d2a693f658"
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
source();sys.path.insert(0,str(ROOT/"upstream"));from arithmetic import share
def compare(a,b):
 av,bv=sum(a),sum(b)
 if not av or not bv:raise ValueError("each invented row needs positive total")
 rows=[]
 for i,(x,y)in enumerate(zip(a,b,strict=True),1):
  p,q=share(F(x),F(av)),share(F(y),F(bv))
  left,right=x*bv,y*av
  if (p==q)!=(left==right):raise ArithmeticError("exact fraction cross equality mismatch")
  rows.append({"position":i,"before_count":x,"after_count":y,"before_share":str(p),"after_share":str(q),"signed_share_difference":str(q-p),"cross_products":[left,right],"same_share":p==q})
 if sum(F(r["before_share"])for r in rows)!=1 or sum(F(r["after_share"])for r in rows)!=1 or sum(F(r["signed_share_difference"])for r in rows):raise ArithmeticError("part-to-whole invariant mismatch")
 return {"before_total":av,"after_total":bv,"same_total":av==bv,"same_counts":a==b,"same_proportions":all(r["same_share"]for r in rows),"rows":rows}
def analyze(raw):
 source();d=dec(raw);fields(d,"title cases");title=d["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid invented title")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=32:raise ValueError("1–32 invented cases")
 seen=set();results=[]
 for c in d["cases"]:
  fields(c,"id before after");i=c["id"];a,b=c["before"],c["after"]
  if type(i)is not str or not re.fullmatch("card-[0-9]{1,2}",i)or i in seen:raise ValueError("unique invented card ID required")
  if type(a)is not list or type(b)is not list or not 2<=len(a)<=6 or len(a)!=len(b)or any(type(x)is not int or not 0<=x<=12 for x in a+b):raise ValueError("complete invented equal-length 2–6 card rows, integers0–12")
  seen.add(i);results.append({"id":i,**compare(a,b)})
 return {"schema":"sharecards.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"cases":results}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Invented paper-card count rows. Calculate each part-to-whole fraction and compare corresponding shares. No real allocation or data."]
 a=["# Answer key: "+r["title"],CREDIT,""]
 for c in r["cases"]:
  q+=["",c["id"],"Before "+json.dumps([r["before_count"]for r in c["rows"]]),"After "+json.dumps([r["after_count"]for r in c["rows"]]),"Totals ____; each share before/after ____; signed share differences ____; cross products ____; same proportions ____"]
  a.append(c["id"]+": "+json.dumps(c,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"sharecards.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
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
