"""ATHOS AdjacentMean Cards Cards: invented adjacent number-card means."""
import argparse,hashlib,io,json,os,re,sys,tempfile,zipfile
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="941d4d81e41566ff6c70c2ca15e5bfcfd4bf575d4f78071fdd5fa6bbbc656e5f"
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
source();sys.path.insert(0,str(ROOT/"upstream"));from arithmetic import neighbors
def compare(values):
 row=list(map(F,values));m=neighbors(row);reverse=neighbors(row[::-1]);total=sum(m,F(0));identity=sum(row,F(0))-F(values[0]+values[-1],2)
 if reverse!=m[::-1]or total!=identity:raise ArithmeticError("native adjacent mean identity mismatch")
 source_mean=sum(row,F(0))/len(row);mean=total/len(m)if m else None
 return {"values":values,"pairs":[{"left_position":i,"right_position":i+1,"left":values[i-1],"right":values[i],"mean":str(v)}for i,v in enumerate(m,1)],"adjacent_means":list(map(str,m)),"reverse_means":list(map(str,reverse)),"pair_count":len(m),"sum_adjacent_means":str(total),"endpoint_half_sum":str(F(values[0]+values[-1],2)),"source_sum":sum(values),"source_mean":str(source_mean),"mean_of_adjacent_means":None if mean is None else str(mean),"means_equal":None if mean is None else mean==source_mean,"identity_holds":True}
def analyze(raw):
 source();d=dec(raw);fields(d,"title cases");title=d["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid abstract title")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=32:raise ValueError("1–32 invented comparisons")
 seen=set();results=[]
 for c in d["cases"]:
  fields(c,"id values");q=c["id"];v=c["values"]
  if type(q)is not str or not re.fullmatch("card-[0-9]{1,2}",q)or q in seen:raise ValueError("unique invented card ID required")
  if type(v)is not list or not 1<=len(v)<=8 or any(type(x)is not int or not -9<=x<=9 for x in v):raise ValueError("invented row 1–8 exact integers −9..9")
  seen.add(q);results.append({"id":q,**compare(v)})
 return {"schema":"adjacentmean.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"cases":results}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Invented paper number row. Compute means of each overlapping adjacent pair once, reverse the row and compare, then show endpoint-half-sum identity."]
 a=["# Answer key: "+r["title"],CREDIT,""]
 for c in r["cases"]:
  q+=["",c["id"],"Values: "+json.dumps(c["values"]),"Adjacent means ____; reversed row means ____; sum ____; half-sum endpoints ____; mean of original ____; mean of adjacent means or undefined ____; equal? ____"]
  a.append(c["id"]+": "+json.dumps(c,ensure_ascii=False,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"adjacentmean.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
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
