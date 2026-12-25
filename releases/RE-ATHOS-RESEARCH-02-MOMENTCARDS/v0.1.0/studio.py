"""ATHOS MomentCards: complete fictional number-card rows and weighted sums."""
import argparse,hashlib,io,json,os,re,sys,tempfile,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="353aba27d1260b0f5306dde9225d6227605a6c88c9e0e11d0bd2f3a1c89bc11d"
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
 if d.is_symlink() or m.is_symlink() or not m.is_file() or sha(m.read_bytes())!=PIN:raise ValueError("native fragment manifest mismatch")
 for row in m.read_text().splitlines():
  h,n=row.split("  ",1);p=d/n
  if Path(n).name!=n or p.is_symlink() or not p.is_file() or sha(p.read_bytes())!=h:raise ValueError("native fragment mismatch")
source();sys.path.insert(0,str(ROOT/"upstream"));from arithmetic import controls
def compare(a,b):
 rows=[]
 for i,(x,y)in enumerate(zip(a,b,strict=True),1):
  w=[1,i,i*i];before=[t*x for t in w];after=[t*y for t in w]
  rows.append({"position":i,"before":x,"after":y,"weights":w,"before_terms":before,"after_terms":after,"signed_term_changes":[q-p for p,q in zip(before,after)]})
 sums=lambda field:[sum(r[field][k]for r in rows)for k in range(3)]
 av,bv,delta=sums("before_terms"),sums("after_terms"),sums("signed_term_changes")
 if av!=controls(a)or bv!=controls(b)or delta!=[y-x for x,y in zip(av,bv)]:raise ArithmeticError("native weighted-sum arithmetic mismatch")
 return {"rows":rows,"before_sums":av,"after_sums":bv,"signed_sum_changes":delta,"equal_sums":[k==0 for k in delta],"identical_card_rows":a==b}
def analyze(raw):
 source();d=dec(raw);fields(d,"title cases");title=d["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid abstract title")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=32:raise ValueError("1–32 invented comparisons")
 results=[];seen=set()
 for c in d["cases"]:
  fields(c,"id before after");i=c["id"];a,b=c["before"],c["after"]
  if type(i)is not str or not re.fullmatch("card-[0-9]{1,2}",i) or i in seen:raise ValueError("unique invented card ID required")
  if type(a)is not list or type(b)is not list or not 2<=len(a)<=8 or len(a)!=len(b)or any(type(x)is not int or not 0<=x<=5 for x in a+b):raise ValueError("complete invented 2–8 card rows; integers0–5")
  seen.add(i);results.append({"id":i,**compare(a,b)})
 return {"schema":"momentcards.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"cases":results}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Complete invented number-card rows. For each position i, multiply value by 1, i and i squared. Compare before and after sums and signed changes. No missing numbers."]
 a=["# Answer key: "+r["title"],CREDIT,""]
 for c in r["cases"]:
  q+=["",c["id"],"Before: "+json.dumps([x["before"]for x in c["rows"]]),"After: "+json.dumps([x["after"]for x in c["rows"]])]
  for row in c["rows"]:q.append(f"Position {row['position']}: three before terms ____; after terms ____; changes ____")
  q.append("Three before/after sums ____; signed differences ____; equal sums ____")
  a.append(c["id"]+": "+json.dumps(c,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"momentcards.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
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
