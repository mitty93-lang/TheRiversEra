"""GrayStep Studio: invented grayscale number-grid quantization exercises."""
import argparse,hashlib,html,io,json,os,re,sys,tempfile,zipfile
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parent
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
PIN="26d5678ece064dcfccf1a8894501ea7a66d0fb92b8b39fceb40c5c31ecca6ec9"
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,indent=2)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:
  if k in d:raise ValueError("duplicate JSON key")
  d[k]=v
 return d
def decode(b):return json.loads(b.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite number")))
def fields(x,keys):
 if type(x)is not dict or set(x)!=set(keys.split()):raise ValueError("unexpected fields")
def integer(x,lo,hi):
 if type(x)is not int or not lo<=x<=hi:raise ValueError("invalid bounded integer")
 return x
def native():
 d=ROOT/"upstream";m=d/"SHA256SUMS"
 if d.is_symlink() or m.is_symlink() or not m.is_file() or sha(m.read_bytes())!=PIN:raise ValueError("original manifest mismatch")
 for row in m.read_text().splitlines():
  h,n=row.split("  ",1);p=d/n
  if Path(n).name!=n or p.is_symlink() or not p.is_file() or sha(p.read_bytes())!=h:raise ValueError("original source mismatch")
native();sys.path.insert(0,str(ROOT/"upstream"));import grayledger
def pgm(rows,maximum):
 return f"P5\n{len(rows[0])} {len(rows)}\n{maximum}\n".encode()+b"".join(v.to_bytes(1 if maximum<256 else 2,"big") for r in rows for v in r)
def quantize(v,s,t,rule):
 n=v*t
 return n//s if rule=="floor" else (2*n+s)//(2*s)
def normalize(x):
 fields(x,"title maxval rows target_maxvals")
 title=x["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid fictional title")
 s=integer(x["maxval"],1,65535);rows=x["rows"]
 if type(rows)is not list or not 1<=len(rows)<=8 or type(rows[0])is not list or not 1<=len(rows[0])<=8:raise ValueError("1–8 by 1–8 invented numeric grid required")
 for r in rows:
  if type(r)is not list or len(r)!=len(rows[0]):raise ValueError("rectangular grid required")
  for v in r:integer(v,0,s)
 ts=x["target_maxvals"]
 if type(ts)is not list or not 1<=len(ts)<=4:raise ValueError("one to four target scales")
 for t in ts:integer(t,1,s)
 if len(set(ts))!=len(ts):raise ValueError("duplicate scale")
 return title,s,rows,ts
def page(title,body):
 return ('<!doctype html>\n<html lang="en"><meta charset="utf-8"><title>'+html.escape(title)+'</title><main><h1>'+html.escape(title)+'</h1><p>'+CREDIT+'</p>'+body+'</main></html>\n').encode()
def table(rows,cap):
 return "<table><caption>"+html.escape(cap)+"</caption><tbody>"+"".join("<tr><th scope=\"row\">"+str(i+1)+"</th>"+"".join("<td>"+html.escape(str(v))+"</td>" for v in r)+"</tr>" for i,r in enumerate(rows))+"</tbody></table>"
def evaluate(raw):
 native();title,s,rows,ts=normalize(decode(raw));src=pgm(rows,s)
 files={"source.json":raw,"source-grid.pgm":src}
 report={"schema":"graystep.v1","source_sha256":sha(raw),"original_manifest":PIN,"credit":CREDIT,"source_audit":grayledger.audit(src),"trials":[]}
 worksheet="<p>Invented numbers only. For each target maximum, compute floor and nearest-half-up rounding of sample × target / source maximum. Compare the normalized exact differences.</p>"+table(rows,"Source numerical grid, maximum "+str(s))
 answers=""
 for t in ts:
  worksheet+="<h2>Target "+str(t)+"</h2>"+table([["____"]*len(rows[0]) for _ in rows],"Floor answer")+table([["____"]*len(rows[0]) for _ in rows],"Nearest half-up answer")
  for rule in ["floor","nearest-half-up"]:
   result=[[quantize(v,s,t,rule) for v in r] for r in rows]
   diff=[[F(q,t)-F(v,s) for q,v in zip(qr,r)] for qr,r in zip(result,rows)]
   errors=[e for r in diff for e in r]
   data=pgm(result,t);name=f"target-{t}-{rule}.pgm";files[name]=data
   a={"target_maxval":t,"rule":rule,"grid":result,"normalized_signed_differences":[list(map(str,r)) for r in diff],"mean_absolute_difference":str(sum(map(abs,errors),F(0))/len(errors)),"max_absolute_difference":str(max(map(abs,errors))),"exact_cells":sum(e==0 for e in errors),"pgm":name,"audit":grayledger.audit(data)}
   report["trials"].append(a);answers+="<h2>Target "+str(t)+" "+rule+"</h2>"+table(result,"Mapped values")+table(a["normalized_signed_differences"],"Exact signed normalized differences")+"<p>Mean absolute difference "+a["mean_absolute_difference"]+"; maximum "+a["max_absolute_difference"]+"; exact cells "+str(a["exact_cells"])+"</p>"
 files.update({"worksheet.html":page(title,worksheet),"answer-key.html":page("Answer key: "+title,answers),"report.json":enc(report)})
 return files
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"graystep.files.v1","files":{k:sha(v) for k,v in sorted(out.items())}})
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w") as z:
  for k,v in sorted(out.items()):
   i=zipfile.ZipInfo(k,(2020,1,1,0,0,0));i.create_system=3;i.external_attr=0o100600<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 return b.getvalue()
def read(p,limit):
 p=Path(p)
 if p.is_symlink() or not p.is_file():raise ValueError("regular local source required")
 with p.open("rb") as f:b=f.read(limit+1)
 if len(b)>limit:raise ValueError("source bound")
 return b
def write(p,b):
 p=Path(p)
 if p.exists() or p.is_symlink() or not p.parent.is_dir():raise ValueError("fresh output required")
 with tempfile.TemporaryDirectory(dir=p.parent) as d:
  t=Path(d)/"packet";t.write_bytes(b);t.chmod(0o600);os.link(t,p)
def main():
 a=argparse.ArgumentParser(description=__doc__);s=a.add_subparsers(dest="cmd",required=True)
 for k,ns in [("review",["source"]),("build",["source","output"]),("verify",["source","packet"])]:
  p=s.add_parser(k)
  for n in ns:p.add_argument(n)
 z=a.parse_args()
 try:
  raw=read(z.source,20000)
  if z.cmd=="review":print(evaluate(raw)["report.json"].decode(),end="")
  else:
   b=packet(raw)
   if z.cmd=="build":write(z.output,b)
   elif b!=read(z.packet,1000000):raise ValueError("packet differs from trusted source replay")
   print(enc({"sha256":sha(b),"bytes":len(b),"command":z.cmd}).decode(),end="")
  return 0
 except (ValueError,TypeError,KeyError,ArithmeticError,OSError,RecursionError) as e:a.exit(2,"Held: "+str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
