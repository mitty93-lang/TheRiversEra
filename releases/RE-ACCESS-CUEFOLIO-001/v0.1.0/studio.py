"""CueFolio: classroom caption layout rehearsal from fictional authored text, without media."""
import argparse,hashlib,io,json,os,re,sys,tempfile,unicodedata,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(items):
 d={}
 for k,v in items:
  if k in d:raise ValueError("duplicate key")
  d[k]=v
 return d
def decode(b):return json.loads(b.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite number")))
def fields(x,names):
 if type(x) is not dict or set(x)!=set(names.split()):raise ValueError("unexpected fields")
def integer(x,lo,hi):
 if type(x) is not int or not lo<=x<=hi:raise ValueError("integer outside bounds")
 return x
def text(x,minlen,maxlen):
 if type(x) is not str or not minlen<=len(x)<=maxlen or x!=x.strip() or any(not c.isprintable() for c in x) or any(c in x for c in "<>&") or "-->" in x:raise ValueError("invalid literal fictional text")
 return x
def native():
 d=ROOT/"upstream"; m=d/"SHA256SUMS"
 if d.is_symlink() or m.is_symlink() or sha(m.read_bytes())!=PIN:raise ValueError("original manifest changed")
 for l in m.read_text().splitlines():
  h,n=l.split("  ",1);p=d/n
  if Path(n).name!=n or p.is_symlink() or not p.is_file() or sha(p.read_bytes())!=h:raise ValueError("original source changed")
PIN="57b1fa6c6214202f513a66dc0c3f1d54bf4a2df7efe56a395708669e204b40c2"
native()
sys.path.insert(0,str(ROOT/"upstream"))
import cuepace
def timing(ms):
 h,r=divmod(ms,3600000);m,r=divmod(r,60000);s,z=divmod(r,1000)
 return f"{h:02d}:{m:02d}:{s:02d}.{z:03d}"
def normalize(x):
 fields(x,"title criteria cues")
 title=text(x["title"],1,100);c=x["criteria"];fields(c,"wpm max_cpl max_lines min_ms max_ms")
 criteria={"wpm":integer(c["wpm"],1,500),"max_cpl":integer(c["max_cpl"],1,120),"max_lines":integer(c["max_lines"],1,8),"min_ms":integer(c["min_ms"],0,60000),"max_ms":integer(c["max_ms"],1,60000)}
 if criteria["min_ms"]>criteria["max_ms"]:raise ValueError("duration bounds reversed")
 if type(x["cues"]) is not list or not 1<=len(x["cues"])<=80:raise ValueError("1 to 80 fictional cues")
 cues=[];seen=set();last=0
 for q in x["cues"]:
  fields(q,"id words original revised")
  name=q["id"]
  if type(name) is not str or not re.fullmatch("[a-z][a-z0-9-]{0,31}",name) or name in seen:raise ValueError("invalid duplicate cue id")
  seen.add(name)
  if type(q["words"]) is not list or not 1<=len(q["words"])<=80:raise ValueError("1 to 80 literal words")
  words=[text(w,1,80) for w in q["words"]]
  if any(any(c.isspace() for c in w) for w in words):raise ValueError("word contains whitespace")
  item={"id":name,"words":words}
  for side in ("original","revised"):
   a=q[side];fields(a,"start_ms end_ms breaks")
   b=integer(a["start_ms"],0,3600000);e=integer(a["end_ms"],b+1,3600000)
   z=a["breaks"]
   if type(z) is not list or len(z)>7 or any(type(i) is not int or not 1<=i<len(words) for i in z) or z!=sorted(set(z)):raise ValueError("invalid explicit line breaks")
   item[side]={"start_ms":b,"end_ms":e,"breaks":z}
  cues.append(item)
 for side in ("original","revised"):
  starts=[q[side]["start_ms"] for q in cues]
  if starts!=sorted(starts):raise ValueError("cue starts must not decrease in either edition")
 return {"title":title,"criteria":criteria,"cues":cues}
def layout(words,breaks):
 bounds=[0]+breaks+[len(words)]
 return [" ".join(words[a:b]) for a,b in zip(bounds,bounds[1:])]
def vtt(data,side):
 blocks=["WEBVTT"]
 for q in data["cues"]:
  a=q[side]
  blocks.append("\n".join([q["id"],timing(a["start_ms"])+" --> "+timing(a["end_ms"]),*layout(q["words"],a["breaks"])]))
 return ("\n\n".join(blocks)+"\n").encode()
def evaluate(raw):
 native();d=normalize(decode(raw));outs={side+".vtt":vtt(d,side) for side in ("original","revised")}
 audits={};rulemaps={}
 for side in ("original","revised"):
  cues=cuepace.parse(outs[side+".vtt"].decode())
  if len(cues)!=len(d["cues"]):raise ArithmeticError("cue identity mismatch")
  for c,q in zip(cues,d["cues"]):
   if " ".join(c.payload).split(" ")!=q["words"]:raise ArithmeticError("literal words changed")
  a=cuepace.inspect(cues,**d["criteria"])
  ids={c.line:q["id"] for c,q in zip(cues,d["cues"])}
  rulemaps[side]={ids[f["timeline_line"]]:f["rules"] for f in a["findings"]}
  audits[side]=a
 comparisons=[]
 for q in d["cues"]:
  i=q["id"];a=set(rulemaps["original"].get(i,[]));b=set(rulemaps["revised"].get(i,[]))
  comparisons.append({"id":i,"resolved":sorted(a-b),"remaining":sorted(a&b),"introduced":sorted(b-a)})
 report={"title":d["title"],"credit":CREDIT,"source_sha256":sha(raw),"native_manifest_sha256":PIN,"audit":audits,"comparisons":comparisons,"literal_words_preserved":True}
 outs["report.json"]=enc(report);outs["source.json"]=raw
 lines=["# "+d["title"],"",CREDIT,"","Fictional text-only caption rehearsal. No media or accessibility certification.",""]
 for side in ("original","revised"):lines.append(f"{side}: {len(audits[side]['findings'])} flagged cues")
 for c in comparisons:
  lines+=["","## "+c["id"]]+[label+": "+(", ".join(c[label]) or "none") for label in ("resolved","remaining","introduced")]
 outs["reader.md"]=("\n".join(lines)+"\n").encode()
 return outs
def read(p,limit):
 p=Path(p)
 if not p.is_file() or p.is_symlink():raise ValueError("regular local file required")
 with p.open("rb") as f:b=f.read(limit+1)
 if len(b)>limit:raise ValueError("size limit")
 return b
def packet(raw):
 outs=evaluate(raw);outs["manifest.json"]=enc({"schema":"cuefolio.v1","files":{k:sha(v) for k,v in sorted(outs.items())}})
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,"w") as z:
  for k,v in sorted(outs.items()):
   i=zipfile.ZipInfo(k,(2020,1,1,0,0,0));i.create_system=3;i.external_attr=0o100600<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 return buf.getvalue()
def write(p,b):
 p=Path(p)
 if p.exists() or p.is_symlink() or not p.parent.is_dir():raise ValueError("fresh output required")
 with tempfile.TemporaryDirectory(dir=p.parent) as d:
  t=Path(d)/"packet";t.write_bytes(b);t.chmod(0o600);os.link(t,p)
def main():
 a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest="cmd",required=True)
 for k,names in [("review",["source"]),("build",["source","output"]),("verify",["source","packet"])]:
  p=sub.add_parser(k)
  for n in names:p.add_argument(n)
 z=a.parse_args()
 try:
  raw=read(z.source,150000)
  if z.cmd=="review":print(evaluate(raw)["report.json"].decode(),end="")
  else:
   b=packet(raw)
   if z.cmd=="build":write(z.output,b)
   elif b!=read(z.packet,2000000):raise ValueError("packet differs from trusted source replay")
   print(enc({"sha256":sha(b),"bytes":len(b),"command":z.cmd}).decode(),end="")
  return 0
 except (ValueError,TypeError,KeyError,UnicodeError,OSError,RecursionError,ArithmeticError) as e:a.exit(2,"Held: "+str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
