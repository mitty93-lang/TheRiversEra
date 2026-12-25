"""ATHOS TriangleArea Cards: abstract signed triangle areas and rational part fractions."""
import argparse,hashlib,io,json,os,re,sys,tempfile,zipfile
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="24c6b3a3f990dfc8edd91c158f0ab16502578e3d87b9c3376fec623e9a61fd04"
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
source();sys.path.insert(0,str(ROOT/"upstream"));from arithmetic import sub,cross
def rational(x):
 if type(x)is int and -20<=x<=20:return F(x)
 if type(x)is str and re.fullmatch("-?[0-9]{1,3}(?:/[1-9][0-9]{0,2})?",x):
  z=F(x)
  if -20<=z<=20:return z
 raise ValueError("bounded exact rational coordinate required")
def pair(x):
 if type(x)is not list or len(x)!=2:raise ValueError("exact coordinate pair required")
 return tuple(map(rational,x))
def area(a,b,c):return cross(sub(b,a),sub(c,a))/2
def analyze(raw):
 source();x=dec(raw);fields(x,"title vertices points");title=x["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid abstract title")
 if type(x["vertices"])is not list or len(x["vertices"])!=3:raise ValueError("exactly three ordered vertices")
 a,b,c=map(pair,x["vertices"]);whole=area(a,b,c)
 if not whole:raise ValueError("degenerate triangle")
 if type(x["points"])is not list or not 1<=len(x["points"])<=24:raise ValueError("1–24 authored points")
 rows=[];seen=set()
 for p in x["points"]:
  fields(p,"id coordinate");i=p["id"]
  if type(i)is not str or not re.fullmatch("point-[0-9]{1,2}",i) or i in seen:raise ValueError("unique abstract point ID required")
  q=pair(p["coordinate"]);seen.add(i)
  parts=[area(q,b,c),area(a,q,c),area(a,b,q)]
  w=[v/whole for v in parts]
  if sum(parts)!=whole or sum(w)!=1:raise ArithmeticError("signed part identity mismatch")
  if min(w)<0:status="outside"
  elif sum(v==0 for v in w)==2:status="vertex"
  elif min(w)==0:status="edge"
  else:status="interior"
  rows.append({"id":i,"coordinate":list(map(str,q)),"signed_subareas":list(map(str,parts)),"signed_area_sum":str(sum(parts)),"area_fractions":list(map(str,w)),"fraction_sum":str(sum(w)),"absolute_subarea_sum":str(sum(map(abs,parts))),"classification":status})
 return {"schema":"trianglearea.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"vertices":[list(map(str,v))for v in (a,b,c)],"signed_whole_area":str(whole),"absolute_whole_area":str(abs(whole)),"orientation":"counterclockwise" if whole>0 else "clockwise","points":rows}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Abstract triangle A,B,C = "+json.dumps(r["vertices"]),"Oriented area _____; absolute area _____; orientation _____","For each declared point P determine signed areas PBC, APC, ABP, each ratio to whole, and classification. No applied units."]
 a=["# Answer key: "+r["title"],CREDIT,"","Signed whole: "+r["signed_whole_area"]+"; absolute whole: "+r["absolute_whole_area"]+"; orientation: "+r["orientation"]]
 for p in r["points"]:
  q+=["",p["id"]+": "+json.dumps(p["coordinate"]),"Signed parts ____; sum ____; fractions ____; fraction sum ____; absolute part sum ____; classification ____"]
  a.append(p["id"]+": "+json.dumps(p,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"trianglearea.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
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
  raw=read(z.source,20000)
  if z.cmd=="review":print(enc(analyze(raw)).decode(),end="")
  else:
   b=packet(raw)
   if z.cmd=="build":write(z.output,b)
   elif b!=read(z.packet,1000000):raise ValueError("packet differs from source replay")
   print(enc({"sha256":sha(b),"bytes":len(b)}).decode(),end="")
  return 0
 except (ValueError,TypeError,KeyError,ArithmeticError,OSError,RecursionError)as e:a.exit(2,"Held: "+str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
