"""ATHOS BeadRun Cards: complete invented red/blue bead-row arithmetic."""
import argparse,hashlib,io,itertools,json,os,re,sys,tempfile,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="92a89a09e3eee530236b46da6e87640f7789ec9f21cb662625ec3a2ad3349602"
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
source();sys.path.insert(0,str(ROOT/"upstream"));from arithmetic import extend
def inspect(v):
 if type(v)is not str or not re.fullmatch("[RB]{1,12}",v):raise ValueError("1–12 invented R/B bead symbols required")
 runs=[];pos=1
 for k,g in itertools.groupby(v):
  length=len(list(g));runs.append({"symbol":k,"start":pos,"end":pos+length-1,"length":length});pos+=length
 maxima={}
 for color in "RB":
  longest=current=0
  for ch in v:
   if ch==color:longest,current=extend(longest,current)
   else:current=0
  if longest!=max((r["length"]for r in runs if r["symbol"]==color),default=0):raise ArithmeticError("original longest-run count differs from literal grouping")
  maxima[color]=longest
 return {"sequence":v,"counts":{c:v.count(c)for c in "RB"},"runs":runs,"run_count":len(runs),"longest":maxima,"change_positions":[i+1 for i in range(1,len(v))if v[i]!=v[i-1]]}
def compare(a,b):
 x,y=inspect(a),inspect(b)
 if len(a)!=len(b):raise ValueError("same number of invented bead positions required")
 return {"first":x,"second":y,"same_counts":x["counts"]==y["counts"],"same_sequence":a==b,"same_longest_by_color":x["longest"]==y["longest"],"changed_positions":[i+1 for i,(p,q)in enumerate(zip(a,b))if p!=q],"signed_run_count_change":y["run_count"]-x["run_count"],"signed_longest_changes":{c:y["longest"][c]-x["longest"][c]for c in "RB"}}
def analyze(raw):
 source();d=dec(raw);fields(d,"title cases");title=d["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid invented title")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=24:raise ValueError("1–24 invented comparisons")
 seen=set();results=[]
 for c in d["cases"]:
  fields(c,"id first second");i=c["id"]
  if type(i)is not str or not re.fullmatch("card-[0-9]{1,2}",i)or i in seen:raise ValueError("unique invented card ID")
  seen.add(i);results.append({"id":i,**compare(c["first"],c["second"])})
 return {"schema":"beadrun.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"cases":results}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Invented bead sequences R/B. Count colors, write each maximal same-color run with one-based start/end/length, longest run of each color, and positions where the color changes."]
 a=["# Answer key: "+r["title"],CREDIT,""]
 for c in r["cases"]:
  q+=["",c["id"]+": "+c["first"]["sequence"]+" / "+c["second"]["sequence"],"First/second counts ____; runs ____; longest ____; color changes ____; same counts/order? ____; changed positions ____; signed run-count and longest-run changes ____"]
  a.append(c["id"]+": "+json.dumps(c,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"beadrun.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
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
