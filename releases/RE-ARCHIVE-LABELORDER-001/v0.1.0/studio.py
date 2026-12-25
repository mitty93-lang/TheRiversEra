"""LabelOrder Cards Cards: invented label-card ordered mapping."""
import argparse,hashlib,io,json,os,re,sys,tempfile,zipfile
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="06e62875b65d5941dcc61bf0be4923a507157eae8c5229bbb97a88ec2f5bac04"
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
source();sys.path.insert(0,str(ROOT/"upstream"));from arithmetic import append_label
KEYS="ABC";COLORS=("red","blue","green")
def compare(mapping,sequence):
 order=[]
 for i in sequence:append_label(order,mapping,i)
 if len(order)!=len(sequence):raise ArithmeticError("native order mismatch")
 return {"mapping":mapping,"sequence":sequence,"ordered_labels":order,"positions":[{"position":i,"symbol":k,"label":v}for i,(k,v)in enumerate(zip(sequence,order),1)],"symbol_counts":{k:sequence.count(k)for k in KEYS if k in mapping},"label_counts":{v:order.count(v)for v in COLORS},"unused_symbols":[k for k in KEYS if k in mapping and k not in sequence],"distinct_used_symbols":len(set(sequence)),"distinct_used_labels":len(set(order)),"same_distinct_count":len(set(sequence))==len(set(order))}
def analyze(raw):
 source();d=dec(raw);fields(d,"title cases");title=d["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid abstract title")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=32:raise ValueError("1–32 invented comparisons")
 seen=set();results=[]
 for c in d["cases"]:
  fields(c,"id mapping sequence");q=c["id"];m,v=c["mapping"],c["sequence"]
  if type(q)is not str or not re.fullmatch("card-[0-9]{1,2}",q)or q in seen:raise ValueError("unique invented card ID required")
  if type(m)is not dict or not 1<=len(m)<=3 or any(k not in KEYS or len(k)!=1 or type(x)is not str or x not in COLORS for k,x in m.items())or type(v)is not str or not re.fullmatch("[ABC]{1,8}",v)or any(k not in m for k in v):raise ValueError("invented A/B/C mapping to red/blue/green and known-symbol sequence 1–8 only")
  seen.add(q);results.append({"id":q,**compare(m,v)})
 return {"schema":"labelorder.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"cases":results}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Invented paper-symbol key. Look up each symbol in the written order, repeating labels when symbols recur. Compare distinct symbols and distinct labels; a key can omit no used symbol."]
 a=["# Answer key: "+r["title"],CREDIT,""]
 for c in r["cases"]:
  q+=["",c["id"],"Mapping: "+json.dumps(c["mapping"],sort_keys=True),"Sequence: "+c["sequence"],"Ordered labels ____; symbol counts ____; label counts ____; unused symbols ____; distinct symbols and distinct labels ____"]
  a.append(c["id"]+": "+json.dumps(c,ensure_ascii=False,sort_keys=True))
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"labelorder.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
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
