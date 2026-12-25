"""ATHOS NestedCount Cards Cards: invented nested paper-card subset counting."""
import argparse,hashlib,io,json,os,re,sys,tempfile,zipfile
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="14748e7ea8dd95a33ed70e392d34d47514c3b13bed39a19078c533e78ec64b79"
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
source();sys.path.insert(0,str(ROOT/"upstream"));from arithmetic import share,comb
def compare(n,i,k):
 all_count=comb(n,k);inside=comb(i,k);outside=all_count-inside;ratio=share(n,i,k)
 if ratio*all_count!=inside or ratio+F(outside,all_count)!=1:raise ArithmeticError("native nested-count identity mismatch")
 return {"total_cards":n,"prefix_cards":i,"subset_size":k,"total_subsets":all_count,"wholly_in_prefix":inside,"not_wholly_in_prefix":outside,"prefix_count_fraction":str(ratio),"other_count_fraction":str(1-ratio),"prefix_has_none":inside==0,"prefix_has_all":outside==0,"empty_subset_case":k==0}
def analyze(raw):
 source();d=dec(raw);fields(d,"title cases");title=d["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid abstract title")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=32:raise ValueError("1–32 invented comparisons")
 seen=set();results=[]
 for c in d["cases"]:
  fields(c,"id total_cards prefix_cards subset_size");q=c["id"];n,i,k=c["total_cards"],c["prefix_cards"],c["subset_size"]
  if type(q)is not str or not re.fullmatch("card-[0-9]{1,2}",q)or q in seen:raise ValueError("unique invented card ID required")
  if any(type(x)is not int for x in (n,i,k))or not 0<=n<=10 or not 0<=i<=n or not 0<=k<=n:raise ValueError("invented total cards 0..10, prefix and subset size 0..total")
  seen.add(q);results.append({"id":q,**compare(n,i,k)})
 return {"schema":"nestedcount.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"cases":results}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Invented paper-card roster numbered 1..n. Count all k-card subsets, those wholly within first i cards, and those not wholly within. Express both as exact fractions of the count."]
 a=["# Answer key: "+r["title"],CREDIT,""]
 for c in r["cases"]:
  q+=["",c["id"],"Total cards: "+str(c["total_cards"])+"; prefix cards: "+str(c["prefix_cards"])+"; subset size: "+str(c["subset_size"]),"Total subsets ____; wholly in prefix ____; not wholly in prefix ____; exact count fractions ____"]
  a.append(c["id"]+": "+json.dumps(c,ensure_ascii=False,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"nestedcount.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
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
