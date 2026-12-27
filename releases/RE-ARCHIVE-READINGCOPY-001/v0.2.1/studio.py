"""Local invented archival catalogue-card review, no real records."""
import argparse,contextlib,hashlib,html,io,json,os,re,sqlite3,sys,zipfile
from pathlib import Path
from datetime import date
from native.date.archivewindow import audit as dateaudit
from native.book.bookidreview import audit as bookaudit
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def sha(b):return hashlib.sha256(b).hexdigest()
def wire(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def unique(x):
 d={}
 for k,v in x:
  if k in d:raise ValueError("duplicate key")
  d[k]=v
 return d
def parse(b):return json.loads(b.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite JSON")))
def fields(x,s):
 if type(x)is not dict or set(x)!=set(s.split()):raise ValueError("unexpected fields")
def label(x):
 if type(x)is not str or not re.fullmatch(r"fictional-[a-z][a-z0-9-]{0,31}",x):raise ValueError("fictional opaque identifier required")
 return x
def txt(x,n):
 if type(x)is not str or not 1<=len(x)<=n or x!=x.strip() or any(not c.isprintable() for c in x):raise ValueError("bounded printable text required")
 return x
def integer(x,lo,hi):
 if type(x)is not int or not lo<=x<=hi:raise ValueError("integer bound")
 return x
def read(p,cap=131072):
 p=Path(p)
 if p.is_symlink() or not p.is_file():raise ValueError("regular source required")
 with p.open("rb") as f:b=f.read(cap+1)
 if len(b)>cap:raise ValueError("source limit")
 return b
def native_review(raw):
 if len(raw)>131072:raise ValueError("source limit")
 d=parse(raw);fields(d,"schema collection window cards")
 if d["schema"]!="archivecard.source.v1":raise ValueError("schema")
 label(d["collection"])
 w=d["window"]
 if type(w)is not list or len(w)!=2 or any(type(t)is not str or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",t) for t in w):raise ValueError("exact two day window")
 start,end=map(date.fromisoformat,w)
 if start>end:raise ValueError("window order")
 cs=d["cards"]
 if type(cs)is not list or not 1<=len(cs)<=48:raise ValueError("1–48 cards")
 seen=set()
 for c in cs:
  fields(c,"id title date isbn");k=label(c["id"])
  if k in seen or k==d["collection"]:raise ValueError("duplicate card/collection ID")
  seen.add(k);txt(c["title"],100);txt(c["date"],21);txt(c["isbn"],40)
 b=bookaudit([c["isbn"] for c in cs]);group={}
 for g in b["duplicate_valid_groups"]:
  for i in g:group[i]=[cs[j-1]["id"] for j in g]
 rows=[]
 for i,c in enumerate(cs,1):
  issues=[];bounds=None;overlap="invalid-date"
  try:
   v=dateaudit([c["date"]])["records"][0];bounds={"precision":v["precision"],"possible":v["possible"],"guaranteed":v["guaranteed"]}
   def meets(r):return r is not None and date.fromisoformat(r[0])<=end and start<=date.fromisoformat(r[1])
   overlap="guaranteed-overlap" if meets(v["guaranteed"]) else "possible-overlap" if meets(v["possible"]) else "outside"
  except ValueError:issues.append("invalid-date")
  status="format" if i in b["format_issue_rows"] else "checksum" if i in b["checksum_issue_rows"] else "checksum-valid"
  if status!="checksum-valid":issues.append("isbn-"+status)
  if overlap=="outside":issues.append("outside-window")
  rows.append({"id":c["id"],"title":c["title"],"date_bounds":bounds,"window_overlap":overlap,"isbn_status":status,"duplicate_card_ids":group.get(i,[]),"issues":issues})
 r={"schema":"archivecard.review.v1","credit":CREDIT,"collection":d["collection"],"window":w,"source_sha256":sha(raw),"cards":rows}
 r["review_sha256"]=sha(wire(r));return r
def selected(raw,dec):
 r=native_review(raw);d=parse(dec);fields(d,"schema source_sha256 review_sha256 decisions")
 if d["schema"]!="archivecard.decisions.v1" or d["source_sha256"]!=r["source_sha256"] or d["review_sha256"]!=r["review_sha256"]:raise ValueError("stale review/source")
 if type(d["decisions"])is not list or len(d["decisions"])!=len(r["cards"]):raise ValueError("complete explicit decisions required")
 m={}
 for v in d["decisions"]:
  fields(v,"id disposition");k=label(v["id"])
  if k in m or v["disposition"] not in ("include","hold","omit"):raise ValueError("decision shape")
  m[k]=v["disposition"]
 if set(m)!={v["id"] for v in r["cards"]}:raise ValueError("decision inventory")
 rows=[];counts={k:0 for k in ("include","hold","omit")}
 for v in r["cards"]:
  k=v["id"];a=m[k];counts[a]+=1
  if a=="include":
   if v["issues"] or any(j!=k and m[j]=="include" for j in v["duplicate_card_ids"]):raise ValueError("ineligible card or more than one duplicate-group member")
   rows.append({j:v[j] for j in ("id","title","date_bounds","window_overlap","isbn_status")})
 o={"schema":"archivecard.reading-copy.v1","credit":CREDIT,"collection":r["collection"],"window":r["window"],"source_sha256":r["source_sha256"],"review_sha256":r["review_sha256"],"decisions_sha256":sha(dec),"counts":counts,"included_cards":rows}
 o["receipt_sha256"]=sha(wire(o));return o
def bundle(raw,dec,version):
 integer(version,1,128);r=selected(raw,dec);r["version"]=version
 sections=[]
 for x in r["included_cards"]:
  e=lambda v:html.escape(str(v))
  sections.append("<section><h2>"+e(x["title"])+"</h2><p>"+e(x["id"])+"; "+e(x["window_overlap"])+"</p><p>Possible: "+e(x["date_bounds"]["possible"])+"; guaranteed: "+e(x["date_bounds"]["guaranteed"])+"</p><p>ISBN checksum valid; no assignment verified.</p></section>")
 page=("<!doctype html><html lang=en><meta charset=utf-8><title>ArchiveCard reading copy</title><style>body{font:16px system-ui;margin:2rem;max-width:900px}</style><main><h1>Invented catalogue cards</h1><p>"+CREDIT+"</p><p>Version "+str(version)+"; "+html.escape(json.dumps(r["counts"],sort_keys=True))+"</p>"+"".join(sections)+"</main></html>").encode()
 f={"cards.json":wire(r),"reader.html":page};f["SHA256SUMS"]="".join(f"{sha(b)}  {k}\n" for k,b in sorted(f.items())).encode()
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,"w") as z:
  for k,b in sorted(f.items()):
   i=zipfile.ZipInfo(k,(2020,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b,compresslevel=9)
 return buf.getvalue()
def seal(c):
 rows=c.execute("SELECT version,source,decisions FROM editions ORDER BY version LIMIT 129").fetchall()
 if len(rows)>128:raise ValueError("edition cap")
 return rows,sha(wire([[v,sha(a),sha(b) if b is not None else None] for v,a,b in rows]))
def validate(c):
 rows,h=seal(c)
 if c.execute("SELECT id,count,digest FROM inventory").fetchall()!=[(1,len(rows),h)]:raise ValueError("inventory mismatch")
 collection=None;seen=set()
 for i,(v,a,b) in enumerate(rows,1):
  if type(v)is not int or v!=i or type(a)is not bytes or (b is not None and type(b)is not bytes):raise ValueError("invalid history")
  r=native_review(a)
  if collection is None:collection=r["collection"]
  if r["collection"]!=collection or sha(a) in seen:raise ValueError("collection or duplicate source")
  seen.add(sha(a))
  if b is not None:
   if len(b)>131072:raise ValueError("decision cap")
   selected(a,b)
 return rows
@contextlib.contextmanager
def conn(p):
 p=Path(p)
 if p.is_symlink() or not p.is_file():raise ValueError("existing workspace required")
 c=sqlite3.connect(p,timeout=3)
 try:
  c.execute("PRAGMA trusted_schema=OFF");c.execute("BEGIN IMMEDIATE");rows=validate(c);yield c,rows;c.commit()
 except BaseException:c.rollback();raise
 finally:c.close()
def reseal(c):
 rows,h=seal(c)
 if c.execute("UPDATE inventory SET count=?,digest=? WHERE id=1",(len(rows),h)).rowcount!=1:raise ValueError("inventory missing")
def init(p):
 p=Path(p);fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
 try:
  with contextlib.closing(sqlite3.connect(p)) as c, c:
   c.executescript("CREATE TABLE editions(version INTEGER PRIMARY KEY,source BLOB NOT NULL,decisions BLOB);CREATE TABLE inventory(id INTEGER PRIMARY KEY,count INTEGER NOT NULL,digest TEXT NOT NULL);")
   c.execute("INSERT INTO inventory VALUES(1,0,?)",(sha(wire([])),))
 except BaseException:p.unlink();raise
 return {"created":True,"credit":CREDIT}
def intake(db,p,expected):
 integer(expected,0,127);raw=read(p);r=native_review(raw)
 with conn(db) as (c,rows):
  if len(rows)!=expected or any(a==raw for _,a,_ in rows) or rows and native_review(rows[0][1])["collection"]!=r["collection"]:raise ValueError("stale, duplicate or different collection")
  c.execute("INSERT INTO editions VALUES(?,?,NULL)",(expected+1,raw));reseal(c)
 return {"version":expected+1,"review_sha256":r["review_sha256"]}
def review(db,v):
 integer(v,1,128)
 with conn(db) as (_,rows):
  if v>len(rows):raise ValueError("unknown version")
  return native_review(rows[v-1][1])
def approve(db,v,p,pin):
 integer(v,1,128);dec=read(p)
 with conn(db) as (c,rows):
  if v!=len(rows) or rows[-1][2] is not None:raise ValueError("stale or approved")
  o=selected(rows[-1][1],dec)
  if o["receipt_sha256"]!=pin:raise ValueError("preview mismatch")
  c.execute("UPDATE editions SET decisions=? WHERE version=?",(dec,v));reseal(c)
 return o
def preview(db,v,p):
 integer(v,1,128);dec=read(p)
 with conn(db) as (_,rows):
  if v!=len(rows) or rows[-1][2] is not None:raise ValueError("stale or approved")
  return selected(rows[-1][1],dec)
def archive(db,v):
 integer(v,1,128)
 with conn(db) as (_,rows):
  if v>len(rows) or rows[v-1][2] is None:raise ValueError("approved edition required")
  return bundle(rows[v-1][1],rows[v-1][2],v)
def main():
 p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="cmd",required=True)
 a=s.add_parser("init");a.add_argument("db")
 a=s.add_parser("intake");a.add_argument("db");a.add_argument("expected",type=int);a.add_argument("source")
 a=s.add_parser("review");a.add_argument("db");a.add_argument("version",type=int)
 for n in ("preview","approve"):
  a=s.add_parser(n);a.add_argument("db");a.add_argument("version",type=int);a.add_argument("decisions")
  if n=="approve":a.add_argument("receipt")
 a=s.add_parser("export");a.add_argument("db");a.add_argument("version",type=int);a.add_argument("path")
 a=s.add_parser("verify");a.add_argument("source");a.add_argument("decisions");a.add_argument("version",type=int);a.add_argument("path")
 x=p.parse_args()
 try:
  if x.cmd=="init":r=init(x.db)
  elif x.cmd=="intake":r=intake(x.db,x.source,x.expected)
  elif x.cmd=="review":r=review(x.db,x.version)
  elif x.cmd=="preview":r=preview(x.db,x.version,x.decisions)
  elif x.cmd=="approve":r=approve(x.db,x.version,x.decisions,x.receipt)
  elif x.cmd=="export":
   b=archive(x.db,x.version)
   with Path(x.path).open("xb") as f:f.write(b)
   r={"sha256":sha(b)}
  else:
   b=bundle(read(x.source),read(x.decisions),x.version)
   if read(x.path,4*1024*1024)!=b:raise ValueError("archive mismatch")
   r={"verified":True,"sha256":sha(b)}
  print(wire(r).decode(),end="")
 except (ValueError,TypeError,KeyError,RecursionError,OSError,sqlite3.Error,AttributeError,IndexError):p.exit(2,"ArchiveCard held: invalid source, history or receipt\n")
if __name__=="__main__":main()
