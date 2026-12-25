"""ATHOS ScaleSubtract Cards Cards: invented row multiplication and subtraction."""
import argparse,hashlib,io,json,os,re,sys,tempfile,zipfile
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="71dfd897ef4e8c7aa07e34bfafdd2dfadfd2c74063299b00328e79e8f8f0b62a"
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
source();sys.path.insert(0,str(ROOT/"upstream"));from arithmetic import subtract
def compare(a,b,z):
 p=a.copy();products=[z*x for x in b]
 for i,x in enumerate(b):subtract(p,i,z,x)
 recovered=[x+y for x,y in zip(p,products)]
 if recovered!=a or sum(p)!=sum(a)-z*sum(b):raise ArithmeticError("native arithmetic identity mismatch")
 return {"left":a,"right":b,"multiplier":z,"products":products,"result":p,"recovered_left":recovered,"left_total":sum(a),"right_total":sum(b),"product_total":sum(products),"result_total":sum(p),"unchanged_positions":[i for i,(x,y)in enumerate(zip(a,p),1)if x==y],"zero_result_positions":[i for i,x in enumerate(p,1)if x==0],"zero_multiplier":not z,"all_result_zero":not any(p)}
def analyze(raw):
 source();d=dec(raw);fields(d,"title cases");title=d["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid abstract title")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=32:raise ValueError("1–32 invented comparisons")
 seen=set();results=[]
 for c in d["cases"]:
  fields(c,"id left right multiplier");i=c["id"];a,b,z=c["left"],c["right"],c["multiplier"]
  if type(i)is not str or not re.fullmatch("card-[0-9]{1,2}",i)or i in seen:raise ValueError("unique invented card ID required")
  if type(z)is not int or not -3<=z<=3 or any(type(v)is not list or not 1<=len(v)<=6 or any(type(x)is not int or not -6<=x<=6 for x in v)for v in (a,b))or len(a)!=len(b):raise ValueError("two equal nonempty toy rows 1–6, integers −6..6, multiplier −3..3")
  seen.add(i);results.append({"id":i,**compare(a,b,z)})
 return {"schema":"scalesubtract.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"cases":results}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Invented signed number rows. Multiply each right number by multiplier, subtract each product from matching left number, then add products back to recover the left row."]
 a=["# Answer key: "+r["title"],CREDIT,""]
 for c in r["cases"]:
  q+=["",c["id"],"Left: "+json.dumps(c["left"]),"Right: "+json.dumps(c["right"]),"Multiplier: "+str(c["multiplier"]),"Products ____; resulting row ____; recovered left ____; each total ____; unchanged positions ____; zero result positions ____"]
  a.append(c["id"]+": "+json.dumps(c,ensure_ascii=False,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"scalesubtract.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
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
