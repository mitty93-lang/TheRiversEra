"""DecimalView: fictional exact rational display and rounding worksheet."""
import argparse,hashlib,io,json,os,re,sys,tempfile,zipfile
from fractions import Fraction as F
from decimal import Decimal,localcontext,ROUND_HALF_EVEN
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="18f21265e083e759d626d3cfaebdbac3fd7ae10711d439b2a3c85e009735e1e2"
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
source();sys.path.insert(0,str(ROOT/"upstream"));from arithmetic import fmt
def rational(v):
 if type(v)is int and -20<=v<=20:return F(v)
 if type(v)is str and re.fullmatch("-?[0-9]{1,15}(?:/[1-9][0-9]{0,14})?",v):
  q=F(v)
  if -20<=q<=20:return q
 raise ValueError("bounded exact classroom rational required")
def rounding(q,p):
 scale=10**p;lo,rem=divmod(abs(q.numerator)*scale,q.denominator);tie=rem*2==q.denominator
 digits=lo+(rem*2>q.denominator or (tie and lo%2==1))
 a,b=divmod(digits,scale);display=("-"if q<0 else "")+f"{a}.{b:0{p}d}"
 return {"places":p,"display":display,"halfway":tie,"signed_display_difference":str(F(display)-q),"exact":F(display)==q}
def inspect(v):
 q=rational(v);result=[rounding(q,p)for p in (2,4,12)]
 with localcontext() as c:
  c.rounding=ROUND_HALF_EVEN
  native_literal=fmt(q)
  if result[-1]["display"]!=format(Decimal(native_literal),"f"):raise ArithmeticError("original twelve-place numerical display mismatch")
 return {"original":v,"exact_fraction":str(q),"displays":result,"native_twelve_place_literal":native_literal}
def analyze(raw):
 source();d=dec(raw);fields(d,"title cases");title=d["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip()or not title.isprintable():raise ValueError("invalid invented title")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=32:raise ValueError("1–32 invented fraction comparisons")
 seen=set();results=[]
 for c in d["cases"]:
  fields(c,"id first second");i=c["id"]
  if type(i)is not str or not re.fullmatch("card-[0-9]{1,2}",i)or i in seen:raise ValueError("unique invented card ID")
  seen.add(i);a,b=inspect(c["first"]),inspect(c["second"])
  results.append({"id":i,"first":a,"second":b,"same_exact_fraction":F(a["exact_fraction"])==F(b["exact_fraction"]),"comparison":[{"places":x["places"],"same_literal_display":x["display"]==y["display"],"same_display_value":F(x["display"])==F(y["display"])}for x,y in zip(a["displays"],b["displays"])]})
 return {"schema":"decimalview.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"cases":results}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Invented fractions. Round to 2, 4 and 12 decimal places using ties-to-even. Record literal display and exact signed error (display minus fraction), plus equality of each pair."]
 a=["# Answer key: "+r["title"],CREDIT,""]
 for c in r["cases"]:
  q+=["",c["id"]+": "+str(c["first"]["original"])+" / "+str(c["second"]["original"]),"2-place displays ____; 4-place ____; 12-place ____; signed differences ____; exact equality ____; display equivalence ____"]
  a.append(c["id"]+": "+json.dumps(c,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"decimalview.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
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
