"""SpanProof classroom interval-set workshop; no scheduling or physical use."""
import argparse,csv,hashlib,html,io,json,math,re,sys,zipfile
from fractions import Fraction as F
from pathlib import Path
from native.spanproof import analyze,unique
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="athos.spanproof-workshop.v1"
def wire(v):return (json.dumps(v,ensure_ascii=True,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def fields(v,n):
 if type(v)is not dict or set(v)!=set(n.split()):raise ValueError("unexpected fields")
def label(v):
 if type(v)is not str or not re.fullmatch(r"case-[a-z0-9][a-z0-9_-]{0,39}",v):raise ValueError("use case- label")
 return v
def rational(v):
 if type(v)is not str or not re.fullmatch(r"-?[0-9]{1,10}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?",v):raise ValueError("bounded exact rational string required")
 return F(v)
def pair(v):
 if type(v)is not list or len(v)!=2:raise ValueError("two endpoints required")
 a,b=map(rational,v)
 if a>=b:raise ValueError("increasing endpoints required")
 return a,b
def parse(raw):
 if len(raw)>131072:raise ValueError("128 KiB maximum")
 return json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite JSON")))
def analyze_case(c):
 fields(c,"id window left right")
 label(c["id"]);w=pair(c["window"]);sets=[]
 for k in ("left","right"):
  if type(c[k])is not list or len(c[k])>64:raise ValueError("64 spans maximum")
  sets.append([pair(p) for p in c[k]])
 scale=math.lcm(*(x.denominator for p in [w,*sets[0],*sets[1]] for x in p))
 if scale>10**6:raise ValueError("common scale exceeds 1000000")
 sc=lambda p:[int(x*scale) for x in p]
 def native(s):
  q=analyze({"window":sc(w),"spans":[sc(x) for x in s]})
  return {"segments":[[str(F(a,scale)),str(F(b,scale)),d] for a,b,d in q["segments"]],**{k:str(F(q[k],scale)) for k in ("covered_units","gap_units","overlapping_units")},**{k:q[k] for k in ("peak_concurrency","outside_spans","clipped_spans")}}
 a,b=map(native,sets)
 def segments(v):return [(F(x),F(y),d) for x,y,d in v["segments"]]
 aa,bb=segments(a),segments(b)
 endpoints=sorted({x for rows in (aa,bb) for p in rows for x in p[:2]})
 ix=iy=0;rows=[];lengths={k:F(0) for k in ("left_only","right_only","both","neither")}
 histogram={}
 for x,y in zip(endpoints,endpoints[1:]):
  while aa[ix][1]<=x:ix+=1
  while bb[iy][1]<=x:iy+=1
  l,r=aa[ix][2],bb[iy][2]
  category="both" if l and r else "left_only" if l else "right_only" if r else "neither"
  lengths[category]+=y-x;key=f"{l},{r}";histogram[key]=histogram.get(key,F(0))+(y-x)
  rows.append({"lo":str(x),"hi":str(y),"left_depth":l,"right_depth":r,"category":category})
 whole=w[1]-w[0];union=whole-lengths["neither"]
 assert sum(lengths.values())==whole and lengths["left_only"]+lengths["both"]==F(a["covered_units"]) and lengths["right_only"]+lengths["both"]==F(b["covered_units"])
 return {"id":c["id"],"window":list(map(str,w)),"integer_scale":scale,"left_native":a,"right_native":b,"segments":rows,"categories":{k:str(v) for k,v in lengths.items()},"union_length":str(union),"symmetric_difference":str(lengths["left_only"]+lengths["right_only"]),"intersection_over_union":str(lengths["both"]/union) if union else None,"depth_pair_lengths":{k:str(v) for k,v in sorted(histogram.items())}}
def study(raw):
 d=parse(raw);fields(d,"cases")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=16:raise ValueError("1–16 cases required")
 out=[analyze_case(c) for c in d["cases"]]
 if len({c["id"] for c in out})!=len(out):raise ValueError("duplicate case IDs")
 return {"schema":SCHEMA,"credit":CREDIT,"source_sha256":sha(raw),"cases":out}
def export(raw):
 report=study(raw);stream=io.StringIO(newline="");w=csv.writer(stream,lineterminator="\n");w.writerow(["case","lo","hi","left_depth","right_depth","category"])
 tables=[]
 for c in report["cases"]:
  rows=[]
  for t in c["segments"]:
   values=[t[k] for k in ("lo","hi","left_depth","right_depth","category")]
   w.writerow([c["id"],*values]);rows.append("<tr>"+"".join("<td>"+html.escape(str(v))+"</td>" for v in values)+"</tr>")
  tables.append("<h2>"+html.escape(c["id"])+"</h2><p>"+html.escape(json.dumps(c["categories"],sort_keys=True))+"</p><p>Union "+c["union_length"]+"; intersection / union "+str(c["intersection_over_union"])+"</p><table><caption>Common interval partition</caption><thead><tr>"+"".join("<th scope=col>"+i+"</th>" for i in ("Start","End","Left depth","Right depth","Category"))+"</tr></thead><tbody>"+"".join(rows)+"</tbody></table>")
 page=("<!doctype html><html lang=en><meta charset=utf-8><title>SpanProof classroom workshop</title><style>body{font:16px system-ui;margin:2rem}table{border-collapse:collapse}td,th{padding:.4rem;border:1px solid #777}</style><main><h1>Interval-set workshop</h1><p>"+CREDIT+"</p><p>All intervals include the left endpoint and exclude the right.</p>"+"".join(tables)+"</main></html>").encode()
 files={"input.json":raw,"report.json":wire(report),"segments.csv":stream.getvalue().encode(),"report.html":page}
 files["SHA256SUMS"]="".join(f"{sha(v)}  {k}\n" for k,v in sorted(files.items())).encode()
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w") as z:
  for k,v in sorted(files.items()):
   i=zipfile.ZipInfo(k,(2020,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v,compresslevel=9)
 return b.getvalue()
def read(path):
 p=Path(path)
 if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
 with p.open("rb") as f:b=f.read(131073)
 if len(b)>131072:raise ValueError("source too large")
 return b
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("mode",choices=("study","export","verify"));p.add_argument("source");p.add_argument("archive",nargs="?");a=p.parse_args()
 try:
  raw=read(a.source)
  if a.mode=="study":
   if a.archive:raise ValueError("unexpected archive")
   print(wire(study(raw)).decode(),end="");return
  if not a.archive:raise ValueError("archive required")
  b=export(raw);q=Path(a.archive)
  if a.mode=="export":
   with q.open("xb") as f:f.write(b)
  elif q.is_symlink() or not q.is_file() or q.stat().st_size!=len(b) or q.read_bytes()!=b:raise ValueError("archive mismatch")
  print(wire({"mode":a.mode,"sha256":sha(b)}).decode(),end="")
 except (OSError,ValueError,TypeError,KeyError,RecursionError,ArithmeticError) as e:p.exit(2,f"SpanProof held: {e}\n")
if __name__=="__main__":main()
