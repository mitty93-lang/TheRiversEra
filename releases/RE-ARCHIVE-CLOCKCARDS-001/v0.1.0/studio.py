"""ClockCards: fictional classroom offset notation matching worksheet and answer key."""
import argparse,datetime as dt,hashlib,io,json,os,re,sys,tempfile,zipfile
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="2cc12ef7e1616d03f9d211c0ae1a6ee9e04a145801bfc4f4f9365f3c0a9ed3eb"
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,indent=2)+"\n").encode()
def unique(items):
 d={}
 for k,v in items:
  if k in d:raise ValueError("duplicate JSON key")
  d[k]=v
 return d
def dec(b):return json.loads(b.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite value")))
def fields(x,k):
 if type(x)is not dict or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def native():
 d=ROOT/"upstream";m=d/"SHA256SUMS"
 if d.is_symlink() or m.is_symlink() or sha(m.read_bytes())!=PIN:raise ValueError("original manifest mismatch")
 for row in m.read_text().splitlines():
  h,n=row.split("  ",1);p=d/n
  if Path(n).name!=n or p.is_symlink() or not p.is_file() or sha(p.read_bytes())!=h:raise ValueError("original source mismatch")
native();sys.path.insert(0,str(ROOT/"upstream"));import offsetfolio
def ident(x):
 if type(x)is not str or not re.fullmatch("[a-z][a-z0-9-]{0,31}",x):raise ValueError("invalid card id")
 return x
def instant(utc):
 body=utc[:-1];full,_,sub=body.partition(".");d=dt.datetime.fromisoformat(full)
 return F(d.toordinal()*86400+d.hour*3600+d.minute*60+d.second)+(F(int(sub),10**len(sub)) if sub else F(0))
def normalize(x):
 fields(x,"title cards questions");t=x["title"]
 if type(t)is not str or not 1<=len(t)<=100 or t!=t.strip() or not t.isprintable():raise ValueError("invalid fictional title")
 if type(x["cards"])is not list or not 2<=len(x["cards"])<=60:raise ValueError("2–60 invented cards")
 cs=[];ids=set()
 for c in x["cards"]:
  fields(c,"id text");i=ident(c["id"]);v=c["text"]
  if i in ids or type(v)is not str or not offsetfolio.PATTERN.fullmatch(v):raise ValueError("invalid duplicate card or timestamp")
  # Restrict to invented exercises in a fixed classroom calendar, no live event input.
  if not v.startswith("2000-01-"):raise ValueError("invented January 2000 calendar only")
  u,z=offsetfolio.normalize(v);ids.add(i);cs.append({"id":i,"text":v})
 if type(x["questions"])is not list or not 1<=len(x["questions"])<=120:raise ValueError("1–120 explicit card pairs")
 qs=[];seen=set()
 for q in x["questions"]:
  fields(q,"left right");l=ident(q["left"]);r=ident(q["right"])
  if l not in ids or r not in ids or l==r or (l,r) in seen:raise ValueError("invalid duplicate or unknown pair")
  seen.add((l,r));qs.append({"left":l,"right":r})
 return {"title":t,"cards":cs,"questions":qs}
def evaluate(raw):
 native();d=normalize(dec(raw));a=offsetfolio.audit([c["text"] for c in d["cards"]]);cards=[]
 for c,z in zip(d["cards"],a["records"]):cards.append({**c,**z})
 by={q["id"]:q for q in cards};answers=[]
 for q in d["questions"]:
  l=by[q["left"]];r=by[q["right"]];delta=instant(r["utc"])-instant(l["utc"])
  answers.append({**q,"relation":"equal" if not delta else ("left-earlier" if delta>0 else "left-later"),"right_minus_left_seconds":str(delta)})
 groups=[{"utc":g["utc"],"cards":[d["cards"][i-1]["id"] for i in g["rows"]]} for g in a["same_instant"]]
 report={"schema":"clockcards.v1","credit":CREDIT,"title":d["title"],"source_sha256":sha(raw),"native_manifest":PIN,"cards":cards,"equal_groups":groups,"answers":answers}
 worksheet=["# "+d["title"],"",CREDIT,"","Fictional classroom clock notation cards. Which of each pair is earlier, later, or equal? Calculate the signed difference (right minus left) in seconds.","","## Cards"]
 worksheet.extend("- "+c["id"]+": "+c["text"] for c in d["cards"])
 worksheet+=["","## Questions"]
 worksheet.extend(f"{i}. {q['left']} vs {q['right']}: __________________" for i,q in enumerate(d["questions"],1))
 key=["# Answer key: "+d["title"],"",CREDIT,"","## Normalized UTC cards"]
 key.extend("- "+c["id"]+": "+c["utc"]+" (source designator "+c["source_zone"]+")" for c in cards)
 key+=["","## Pair answers"]
 key.extend(f"{i}. {q['left']} vs {q['right']}: {q['relation']}; signed seconds {q['right_minus_left_seconds']}" for i,q in enumerate(answers,1))
 return {"source.json":raw,"report.json":enc(report),"worksheet.md":("\n".join(worksheet)+"\n").encode(),"answer-key.md":("\n".join(key)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"clockcards.files.v1","files":{k:sha(v) for k,v in sorted(out.items())}})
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
  raw=read(z.source,100000)
  if z.cmd=="review":print(evaluate(raw)["report.json"].decode(),end="")
  else:
   b=packet(raw)
   if z.cmd=="build":write(z.output,b)
   elif b!=read(z.packet,1000000):raise ValueError("packet differs from trusted source replay")
   print(enc({"sha256":sha(b),"bytes":len(b),"command":z.cmd}).decode(),end="")
  return 0
 except (ValueError,TypeError,KeyError,ArithmeticError,OSError,RecursionError) as e:a.exit(2,"Held: "+str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
