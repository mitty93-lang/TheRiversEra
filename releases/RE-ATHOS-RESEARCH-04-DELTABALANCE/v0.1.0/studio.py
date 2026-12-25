"""ATHOS DeltaBalance Cards: elementary signed before/after number arithmetic."""
import argparse,hashlib,io,json,os,re,sys,tempfile,zipfile
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="001604f8b34d5a44d162d31f592a0601ae89b7e7bde025efc31e79b4a1fdc5c1"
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
source();sys.path.insert(0,str(ROOT/"upstream"));from arithmetic import delta,summary
def compare(a,b):
 rows=[]
 for i,(x,y)in enumerate(zip(a,b,strict=True),1):
  d=delta({"before":x,"after":y})
  rows.append({"position":i,"before":x,"after":y,"difference":d,"absolute_difference":abs(d),"sign":"positive"if d>0 else "negative"if d<0 else "zero"})
 ds=[r["difference"]for r in rows];total,mean=summary(ds);pos=sum(d for d in ds if d>0);neg=sum(-d for d in ds if d<0);absolute=sum(abs(d)for d in ds)
 if total!=sum(b)-sum(a)or total!=pos-neg or absolute!=pos+neg or mean!=F(total,len(ds)):raise ArithmeticError("native signed difference invariant mismatch")
 return {"rows":rows,"before_sum":sum(a),"after_sum":sum(b),"positive_positions":[r["position"]for r in rows if r["sign"]=="positive"],"negative_positions":[r["position"]for r in rows if r["sign"]=="negative"],"zero_positions":[r["position"]for r in rows if r["sign"]=="zero"],"positive_sum":pos,"negative_magnitude_sum":neg,"signed_total":total,"absolute_total":absolute,"signed_mean":str(mean),"signed_total_zero":not total,"all_positions_equal":not absolute}
def analyze(raw):
 source();d=dec(raw);fields(d,"title cases");title=d["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid abstract title")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=32:raise ValueError("1–32 invented comparisons")
 seen=set();results=[]
 for c in d["cases"]:
  fields(c,"id before after");i=c["id"];a,b=c["before"],c["after"]
  if type(i)is not str or not re.fullmatch("card-[0-9]{1,2}",i)or i in seen:raise ValueError("unique invented card ID required")
  if type(a)is not list or type(b)is not list or not 1<=len(a)<=8 or len(a)!=len(b)or any(type(x)is not int or not -12<=x<=12 for x in a+b):raise ValueError("complete equal-length invented signed rows 1–8, integers −12..12")
  seen.add(i);results.append({"id":i,**compare(a,b)})
 return {"schema":"deltabalance.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"cases":results}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Invented signed number rows. Compute each after-minus-before difference, its sign and magnitude, signed and absolute totals, and exact signed mean."]
 a=["# Answer key: "+r["title"],CREDIT,""]
 for c in r["cases"]:
  q+=["",c["id"],"Before: "+json.dumps([r["before"]for r in c["rows"]]),"After: "+json.dumps([r["after"]for r in c["rows"]]),"Individual differences ____; positive/negative/zero positions ____; positive sum ____; negative magnitude sum ____; signed total ____; absolute total ____; signed mean ____; all positions equal ____"]
  a.append(c["id"]+": "+json.dumps(c,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"deltabalance.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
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
