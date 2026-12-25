"""ATHOS DivideChain Cards Cards: invented chained signed division."""
import argparse,hashlib,io,json,os,re,sys,tempfile,zipfile
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="de5ae36ebd54f1cdb43330d50316ea94bf859305ecbd5af5aa86343411ae77ce"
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
source();sys.path.insert(0,str(ROOT/"upstream"));from arithmetic import quotient_row
def compare(values,a,b):
 original=list(map(F,values));first=quotient_row([original],0,a);chain=quotient_row([first],0,b);direct=quotient_row([original],0,a*b);reversed_order=quotient_row([quotient_row([original],0,b)],0,a)
 restored=[v*a*b for v in chain]
 if chain!=direct or chain!=reversed_order or restored!=original:raise ArithmeticError("native division identity mismatch")
 return {"values":values,"first_divisor":a,"second_divisor":b,"product_divisor":a*b,"first_row":[str(x)for x in first],"chained_row":[str(x)for x in chain],"direct_row":[str(x)for x in direct],"reversed_divisor_order_row":[str(x)for x in reversed_order],"restored_row":[str(x)for x in restored],"chained_total":str(sum(chain)),"original_total":sum(values),"product_positive":a*b>0,"same_values_after_chain":chain==original,"identity_holds":True}
def analyze(raw):
 source();d=dec(raw);fields(d,"title cases");title=d["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid abstract title")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=32:raise ValueError("1–32 invented comparisons")
 seen=set();results=[]
 for c in d["cases"]:
  fields(c,"id values first_divisor second_divisor");i=c["id"];v=c["values"];a,b=c["first_divisor"],c["second_divisor"]
  if type(i)is not str or not re.fullmatch("card-[0-9]{1,2}",i)or i in seen:raise ValueError("unique invented card ID required")
  if type(v)is not list or not 1<=len(v)<=6 or any(type(x)is not int or not -12<=x<=12 for x in v)or any(type(x)is not int or not -6<=x<=6 or not x for x in (a,b)):raise ValueError("invented nonempty rows 1–6 integer cards ±12 and two nonzero divisors ±6")
  seen.add(i);results.append({"id":i,**compare(v,a,b)})
 return {"schema":"dividechain.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"cases":results}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Invented signed number rows. Divide each by first divisor then second, compare with division by product and reversed divisor order, then multiply back."]
 a=["# Answer key: "+r["title"],CREDIT,""]
 for c in r["cases"]:
  q+=["",c["id"],"Values: "+json.dumps(c["values"]),"Divisors: "+str(c["first_divisor"])+", "+str(c["second_divisor"]),"First row ____; chained row ____; direct row ____; reversed divisor order ____; restored row ____; sum after chain ____"]
  a.append(c["id"]+": "+json.dumps(c,ensure_ascii=False,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"dividechain.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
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
