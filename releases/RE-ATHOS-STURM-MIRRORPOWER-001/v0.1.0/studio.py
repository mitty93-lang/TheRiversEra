"""ATHOS MirrorPower Cards Cards: invented even and odd formal power cards."""
import argparse,hashlib,io,json,os,re,sys,tempfile,zipfile
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="4bf06a2a62047e89dbb917427ace2532d34fbbbff0cd21fdf60f549711e65c07"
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
source();sys.path.insert(0,str(ROOT/"upstream"));from arithmetic import evalp
def compare(p,t):
 even=[v if i%2==0 else 0 for i,v in enumerate(p)];odd=[v if i%2 else 0 for i,v in enumerate(p)]
 plus=evalp(p,F(t));minus=evalp(p,F(-t));e=evalp(even,F(t));o=evalp(odd,F(t))
 if plus!=e+o or minus!=e-o or (plus+minus)/2!=e or (plus-minus)/2!=o:raise ArithmeticError("native mirror-power identity mismatch")
 return {"coefficients_low_first":p,"argument":t,"mirror_argument":-t,"even_coefficients":even,"odd_coefficients":odd,"value_at_argument":str(plus),"value_at_mirror":str(minus),"even_value":str(e),"odd_value":str(o),"half_sum":str((plus+minus)/2),"half_difference":str((plus-minus)/2),"equal_values_at_given_pair":plus==minus,"opposite_values_at_given_pair":plus==-minus,"no_odd_terms":not any(odd),"no_even_terms":not any(even),"zero_polynomial":not any(p),"identity_holds":True}
def analyze(raw):
 source();d=dec(raw);fields(d,"title cases");title=d["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid abstract title")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=32:raise ValueError("1–32 invented comparisons")
 seen=set();results=[]
 for c in d["cases"]:
  fields(c,"id coefficients argument");q=c["id"];p,t=c["coefficients"],c["argument"]
  if type(q)is not str or not re.fullmatch("card-[0-9]{1,2}",q)or q in seen:raise ValueError("unique invented card ID required")
  if type(p)is not list or not 1<=len(p)<=6 or any(type(x)is not int or not -3<=x<=3 for x in p)or type(t)is not int or not -3<=t<=3:raise ValueError("invented coefficient row 1–6 and argument, exact integers −3..3")
  seen.add(q);results.append({"id":q,**compare(p,t)})
 return {"schema":"mirrorpower.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"cases":results}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Invented formal coefficient cards. Split even and odd powers; evaluate at the supplied number and its negative. Compare half sum and half difference. Coincidence at one pair does not prove a whole polynomial has only even or odd terms."]
 a=["# Answer key: "+r["title"],CREDIT,""]
 for c in r["cases"]:
  q+=["",c["id"],"Coefficients low first: "+json.dumps(c["coefficients_low_first"]),"Argument: "+str(c["argument"]),"Even/odd coefficient rows ____; values at argument/mirror ____; half sum and half difference ____; no even/odd terms? ____"]
  a.append(c["id"]+": "+json.dumps(c,ensure_ascii=False,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"mirrorpower.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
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
