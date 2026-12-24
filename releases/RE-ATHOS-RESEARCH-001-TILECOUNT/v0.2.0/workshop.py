"""TileCount classroom domino puzzle workshop with exact placement counts."""
import argparse,csv,hashlib,html,io,json,re,sys,zipfile
from fractions import Fraction
from pathlib import Path
from native.domino import parse as native_parse,solve
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="athos.tilecount-workshop.v1"
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def unique(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError("duplicate JSON key")
  out[k]=v
 return out
def decode(raw):
 if len(raw)>65536:raise ValueError("64 KiB source limit")
 return json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite JSON")))
def fields(x,s):
 if type(x)is not dict or set(x)!=set(s.split()):raise ValueError("unexpected fields")
def name(x):
 if type(x)is not str or not re.fullmatch(r"case-[a-z0-9][a-z0-9_-]{0,39}",x):raise ValueError("case- ID required")
 return x
def cells(board):return {(r,c) for r,row in enumerate(board) for c,v in enumerate(row) if v=="."}
def edges(free):
 return [(p,q) for p in sorted(free) for q in ((p[0]+1,p[1]),(p[0],p[1]+1)) if q in free]
def mask(board,removed):
 return ["".join("#" if (r,c) in removed else v for c,v in enumerate(row)) for r,row in enumerate(board)]
def count(board):return int(solve({"board":board})["complete_tilings"])
def pair(p,q):return [list(p),list(q)]
def coord(p,board):
 if type(p)is not list or len(p)!=2 or any(type(v)is not int for v in p) or not 0<=p[0]<len(board) or not 0<=p[1]<len(board[0]):raise ValueError("invalid zero-based row,column")
 return tuple(p)
def review_case(case):
 fields(case,"id board fixed");ident=name(case["id"]);board=native_parse({"board":case["board"]})
 if min(len(board),len(board[0]))>6 or max(len(board),len(board[0]))>8:raise ValueError("workshop board bound: short side <=6 and long side <=8")
 free=cells(board);chosen=[];used=set()
 if type(case["fixed"])is not list or len(case["fixed"])>24:raise ValueError("fixed placement limit")
 for x in case["fixed"]:
  if type(x)is not list or len(x)!=2:raise ValueError("domino needs two endpoints")
  p,q=sorted(coord(t,board) for t in x)
  if p not in free or q not in free or p in used or q in used or abs(p[0]-q[0])+abs(p[1]-q[1])!=1:raise ValueError("fixed domino must use disjoint adjacent open cells")
  used.update((p,q));chosen.append((p,q))
 chosen.sort();available=free-used;residual=mask(board,used);original=count(board);total=count(residual);marginal=[];incident={p:0 for p in available}
 for p,q in edges(available):
  n=count(mask(residual,{p,q}));incident[p]+=n;incident[q]+=n
  marginal.append({"cells":pair(p,q),"orientation":"vertical" if p[0]!=q[0] else "horizontal","count":str(n),"probability":str(Fraction(n,total)) if total else None,"classification":"no-completions" if not total else "impossible" if not n else "forced" if n==total else "optional"})
 if any(n!=total for n in incident.values()):raise ValueError("placement partition identity failed")
 witness=None
 if total:
  remaining=set(available);taken=set(used);w=list(chosen)
  while remaining:
   p=min(remaining);options=[q for q in sorted(remaining) if abs(p[0]-q[0])+abs(p[1]-q[1])==1]
   q=next((q for q in options if count(mask(board,taken|{p,q}))),None)
   if q is None:raise ValueError("native witness mismatch")
   taken.update((p,q));remaining.difference_update((p,q));w.append(tuple(sorted((p,q))))
  if len(taken)!=len(free):raise ValueError("witness coverage mismatch")
  witness=[pair(p,q) for p,q in sorted(w)]
 return {"id":ident,"board":board,"open_cells":len(free),"fixed":[pair(p,q) for p,q in chosen],"original_count":str(original),"conditional_count":str(total),"fraction_satisfying_fixed":str(Fraction(total,original)) if original else None,"residual_board":residual,"remaining_placements":marginal,"cell_partition_identity":True,"witness":witness}
def study(raw):
 d=decode(raw);fields(d,"cases")
 if type(d["cases"])is not list or not 1<=len(d["cases"])<=12:raise ValueError("1–12 cases required")
 values=[review_case(c) for c in d["cases"]]
 if len({v["id"] for v in values})!=len(values):raise ValueError("duplicate case IDs")
 return {"schema":SCHEMA,"credit":CREDIT,"source_sha256":sha(raw),"cases":values}
def export(raw):
 data=study(raw);stream=io.StringIO(newline="");w=csv.writer(stream,lineterminator="\n");w.writerow(["case","row1","column1","row2","column2","orientation","count","probability","classification"])
 sections=[]
 for c in data["cases"]:
  rows=[]
  for e in c["remaining_placements"]:
   a,b=e["cells"];values=[*a,*b,e["orientation"],e["count"],e["probability"],e["classification"]];w.writerow([c["id"],*values]);rows.append("<tr>"+"".join("<td>"+html.escape(str(v) if v is not None else "Undefined")+"</td>" for v in values)+"</tr>")
  sections.append("<h2>"+html.escape(c["id"])+"</h2><pre>"+html.escape("\n".join(c["board"]))+"</pre><p>Original completions: "+c["original_count"]+"; with fixed tiles: "+c["conditional_count"]+"</p><p>Witness: "+html.escape(json.dumps(c["witness"]))+"</p><table><caption>Remaining placement counts</caption><thead><tr>"+"".join("<th scope=col>"+x+"</th>" for x in ("Row 1","Column 1","Row 2","Column 2","Orientation","Count","Probability","Class"))+"</tr></thead><tbody>"+"".join(rows)+"</tbody></table>")
 page=("<!doctype html><html lang=en><meta charset=utf-8><title>TileCount puzzle workshop</title><style>body{font:16px system-ui;margin:2rem}table{border-collapse:collapse}td,th{padding:.35rem;border:1px solid #777}</style><main><h1>Domino puzzle workshop</h1><p>"+CREDIT+"</p><p>Coordinates are zero-based row,column. Only complete abstract tilings count.</p>"+"".join(sections)+"</main></html>").encode()
 f={"input.json":raw,"report.json":enc(data),"placements.csv":stream.getvalue().encode(),"report.html":page};f["SHA256SUMS"]="".join(f"{sha(v)}  {k}\n" for k,v in sorted(f.items())).encode()
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w") as z:
  for k,v in sorted(f.items()):
   i=zipfile.ZipInfo(k,(2020,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v,compresslevel=9)
 return b.getvalue()
def read(p):
 p=Path(p)
 if p.is_symlink() or not p.is_file():raise ValueError("regular local source required")
 with p.open("rb") as f:b=f.read(65537)
 if len(b)>65536:raise ValueError("source too large")
 return b
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("mode",choices=("study","export","verify"));p.add_argument("source");p.add_argument("archive",nargs="?");a=p.parse_args()
 try:
  raw=read(a.source)
  if a.mode=="study":
   if a.archive:raise ValueError("unexpected archive")
   print(enc(study(raw)).decode(),end="");return
  if not a.archive:raise ValueError("archive required")
  expected=export(raw);q=Path(a.archive)
  if a.mode=="export":
   with q.open("xb") as f:f.write(expected)
  elif q.is_symlink() or not q.is_file() or q.stat().st_size!=len(expected) or q.read_bytes()!=expected:raise ValueError("archive mismatch")
  print(enc({"mode":a.mode,"sha256":sha(expected)}).decode(),end="")
 except (ValueError,TypeError,KeyError,RecursionError,OSError,ArithmeticError) as e:p.exit(2,f"TileCount held: {e}\n")
if __name__=="__main__":main()
