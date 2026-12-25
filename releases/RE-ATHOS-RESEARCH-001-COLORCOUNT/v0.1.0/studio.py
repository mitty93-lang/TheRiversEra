"""ATHOS ColorCount Cards: finite invented color-card combination counts."""
import argparse,hashlib,io,itertools,json,os,sys,tempfile,zipfile
from math import comb
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="c654f76be3babe29d59bcfa976db136bc5cdaf6cc1ca7729b530babdbf30af2f"
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
COLORS=("red","blue","green")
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
def integer(v,lo,hi):
 if type(v)is not int or not lo<=v<=hi:raise ValueError("bounded invented integers required")
 return v
def source():
 d=ROOT/"upstream";m=d/"SHA256SUMS"
 if d.is_symlink() or m.is_symlink() or not m.is_file() or sha(m.read_bytes())!=PIN:raise ValueError("native excerpt manifest mismatch")
 for row in m.read_text().splitlines():
  h,n=row.split("  ",1);p=d/n
  if Path(n).name!=n or p.is_symlink() or not p.is_file() or sha(p.read_bytes())!=h:raise ValueError("native excerpt mismatch")
 f=(d/"count-fragment.txt").read_bytes()
 if sha(f)!="f3bdd34422e30571eb1f0f1c57591da55073c569e9d91f5f8ff7b9475899dba6" or f not in Path(__file__).read_bytes():raise ValueError("original count fragment differs")
def original_binary(n,k,s):
 low=max(0,s-(n-k));high=min(k,s)
 z=comb(n,s)
 all_knots=[(x,comb(k,x)*comb(n-k,s-x))for x in range(low,high+1)]
 if sum(v for _,v in all_knots)!=z:raise ArithmeticError("original binary sum mismatch")
 return dict(all_knots),z
def compare(counts,size):
 n=sum(counts);rows=[]
 for v in itertools.product(*(range(c+1)for c in counts)):
  if sum(v)!=size:continue
  factors=[comb(c,k)for c,k in zip(counts,v)];total=factors[0]*factors[1]*factors[2]
  rows.append({"counts":dict(zip(COLORS,v)),"factors":dict(zip(COLORS,factors)),"total":total})
 whole=sum(r["total"]for r in rows);marginals=[]
 if whole!=comb(n,size):raise ArithmeticError("whole binomial equality mismatch")
 for i,c in enumerate(counts):
  by={k:sum(r["total"]for r in rows if r["counts"][COLORS[i]]==k)for k in range(c+1)}
  by={k:v for k,v in by.items()if v}
  orig,z=original_binary(n,c,size)
  if by!=orig or z!=whole:raise ArithmeticError("native binary grouping mismatch")
  marginals.append({"color":COLORS[i],"rows":[{"count":k,"total":v}for k,v in sorted(by.items())]})
 return {"counts":dict(zip(COLORS,counts)),"subset_size":size,"compositions":rows,"total_subsets":whole,"color_grouped_counts":marginals}
def analyze(raw):
 source();d=dec(raw);fields(d,"title cases");title=d["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid invented title")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=24:raise ValueError("1–24 invented cases")
 seen=set();results=[]
 for c in d["cases"]:
  fields(c,"id colors subset_size");i=c["id"]
  if type(i)is not str or not i.startswith("card-") or not 1<=len(i[5:])<=2 or any(ch not in "0123456789" for ch in i[5:]) or i in seen:raise ValueError("unique invented card ID required")
  fields(c["colors"],"red blue green");counts=[integer(c["colors"][k],0,4)for k in COLORS]
  if not sum(counts):raise ValueError("at least one invented card")
  size=integer(c["subset_size"],0,sum(counts));seen.add(i)
  results.append({"id":i,**compare(counts,size)})
 return {"schema":"colorcount.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"cases":results}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Invented red, blue and green labeled paper cards. Count unordered subsets of the stated size grouped by their three color counts. No random draw."]
 a=["# Answer key: "+r["title"],CREDIT,""]
 for c in r["cases"]:
  q+=["",c["id"]+": "+json.dumps(c["counts"])+", subset size "+str(c["subset_size"])]
  for row in c["compositions"]:q.append(json.dumps(row["counts"])+": three binomial factors ____; product ____")
  q.append("Sum of all subsets ____; grouped counts by each color ____")
  a.append(c["id"]+": "+json.dumps(c,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"colorcount.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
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
