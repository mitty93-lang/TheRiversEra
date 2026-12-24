"""FolioLinks Review Studio: local metadata-only EPUB structural review."""
import argparse,hashlib,html,io,json,re,secrets,sqlite3,subprocess,sys,tempfile,zipfile
from contextlib import closing,contextmanager
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
from urllib.parse import parse_qs
from legacy import foliolinks
from xml.etree import ElementTree as ET
LIMIT=32_000_000
ROOT=Path(__file__).resolve().parent
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(o):return json.dumps(o,sort_keys=True,indent=2,allow_nan=False).encode()
def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError("Duplicate JSON field")
        out[k]=v
    return out
def parse(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("Invalid JSON")))
def pos(v,minval=1):
    if type(v)is not int or not minval<=v<=1_000_000:raise ValueError("Exact integer required")
    return v
def name(v):
    if type(v)is not str or not re.fullmatch("[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",v):raise ValueError("Invalid collection ID")
    return v
def pin(v):
    if type(v)is not str or not re.fullmatch("[0-9a-f]{64}",v):raise ValueError("Exact SHA-256 required")
    return v
def source(path,expected):
    pin(expected)
    with Path(path).open("rb") as f:b=f.read(LIMIT+1)
    if len(b)>LIMIT or sha(b)!=expected:raise ValueError("Source size or pin mismatch")
    return b
def audit(raw):
    # Work on an isolated exact copy, read only package metadata via unchanged original engine.
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/"source.epub";p.write_bytes(raw)
        return foliolinks.audit(p)
def engine_pin():return sha((ROOT/"legacy"/"foliolinks.py").read_bytes())
@contextmanager
def db(path,write=False):
    with closing(sqlite3.connect(path,timeout=10)) as c:
        c.row_factory=sqlite3.Row;c.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        with c:yield c
def validate_history(report,hist):
    if type(hist)is not list:raise ValueError("Invalid history")
    rev={}
    for r in hist:
        if type(r)is not dict or set(r)!={"position","revision","status","note"}:raise ValueError("Invalid review row")
        p=pos(r["position"]);v=pos(r["revision"])
        if p>len(report["reading_order"]) or v!=rev.get(p,0)+1 or r["status"] not in ("checked","needs_review","deferred") or type(r["note"])is not str or len(r["note"])>500:raise ValueError("Invalid review history")
        rev[p]=v
    return hist
class Studio:
    def __init__(self,path):
        self.path=path;existed=Path(path).exists()
        with db(path,True) as c:
            tables={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
            if not tables:
                if existed:raise ValueError("Existing database lacks inventory pin")
                c.execute("CREATE TABLE docs(name TEXT NOT NULL,v INTEGER NOT NULL,parent INTEGER,pin TEXT NOT NULL,report BLOB NOT NULL,PRIMARY KEY(name,v),UNIQUE(name,pin))")
                c.execute("CREATE TABLE reviews(name TEXT NOT NULL,v INTEGER NOT NULL,position INTEGER NOT NULL,revision INTEGER NOT NULL,status TEXT NOT NULL,note TEXT NOT NULL,PRIMARY KEY(name,v,position,revision))")
                c.execute("CREATE TABLE integrity(id INTEGER PRIMARY KEY CHECK(id=1),schema TEXT NOT NULL,docs INTEGER NOT NULL,reviews INTEGER NOT NULL,digest TEXT NOT NULL)")
                self.seal(c,initial=True)
            elif tables!={"docs","reviews","integrity"}:raise ValueError("Unpinned or unsupported database schema")
            self.check(c)
    def inventory(self,c):
        docs=[];reports={};versions={}
        for r in c.execute("SELECT name,v,parent,pin,report FROM docs ORDER BY name,v"):
            n=name(r["name"]);v=pos(r["v"]);p=r["parent"];h=pin(r["pin"])
            previous=versions.setdefault(n,set())
            if v!=len(previous)+1 or (v==1 and p is not None) or (v>1 and (type(p)is not int or p not in previous)):raise ValueError("Invalid stored lineage")
            previous.add(v)
            raw=r["report"];rep=parse(raw)
            if type(rep)is not dict or set(rep)!={"package","manifest_resources","reading_order"} or type(rep["package"])is not str or type(rep["manifest_resources"])is not int or rep["manifest_resources"]<1 or type(rep["reading_order"])is not list or not rep["reading_order"] or any(type(x)is not str for x in rep["reading_order"]) or enc(rep)!=raw:raise ValueError("Invalid stored report")
            reports[(n,v)]=rep
            docs.append({"name":n,"version":v,"parent":p,"pin":h,"report_sha256":sha(raw)})
        reviews=[];grouped={}
        for r in c.execute("SELECT name,v,position,revision,status,note FROM reviews ORDER BY name,v,position,revision"):
            n=name(r["name"]);v=pos(r["v"]);key=(n,v)
            if key not in reports:raise ValueError("Orphan review")
            row={k:r[k] for k in ("position","revision","status","note")}
            grouped.setdefault(key,[]).append(row)
            reviews.append({"name":n,"version":v,**row})
        for key,hist in grouped.items():validate_history(reports[key],hist)
        return len(docs),len(reviews),sha(enc({"docs":docs,"reviews":reviews}))
    def check(self,c):
        actual=self.inventory(c)
        rows=c.execute("SELECT id,schema,docs,reviews,digest FROM integrity").fetchall()
        if len(rows)!=1 or tuple(rows[0])!=(1,"foliolinks.inventory.v1",*actual):raise ValueError("Committed inventory mismatch")
    def seal(self,c,initial=False):
        actual=self.inventory(c)
        if initial:c.execute("INSERT INTO integrity VALUES(1,'foliolinks.inventory.v1',?,?,?)",actual)
        else:
            cur=c.execute("UPDATE integrity SET docs=?,reviews=?,digest=? WHERE id=1",actual)
            if cur.rowcount!=1:raise ValueError("Missing inventory pin")

    def import_epub(self,collection,file,expected_sha256,parent=None):
        name(collection);raw=source(file,expected_sha256);rep=audit(raw)
        with db(self.path,True) as c:
            self.check(c)
            v=c.execute("SELECT COALESCE(MAX(v),0)+1 FROM docs WHERE name=?",(collection,)).fetchone()[0]
            if (v==1 and parent is not None) or (v>1 and (type(parent)is not int or not c.execute("SELECT 1 FROM docs WHERE name=? AND v=?",(collection,parent)).fetchone())):raise ValueError("Explicit existing parent required")
            c.execute("INSERT INTO docs VALUES(?,?,?,?,?)",(collection,v,parent,expected_sha256,enc(rep)))
            self.seal(c)
        return {"collection":collection,"version":v,"parent":parent,"source_sha256":expected_sha256,"report":rep}
    def get(self,c,collection,version):
        self.check(c)
        name(collection);pos(version);r=c.execute("SELECT * FROM docs WHERE name=? AND v=?",(collection,version)).fetchone()
        if not r:raise ValueError("Unknown version")
        rep=parse(r["report"])
        hist=validate_history(rep,[dict(x) for x in c.execute("SELECT position,revision,status,note FROM reviews WHERE name=? AND v=? ORDER BY position,revision",(collection,version))])
        return {"collection":collection,"version":version,"parent":r["parent"],"source_sha256":r["pin"],"report":rep,"history":hist}
    def list(self):
        with db(self.path) as c:
            self.check(c)
            return {"versions":[dict(r) for r in c.execute("SELECT name,v,parent,pin FROM docs ORDER BY name,v")]}
    def review(self,collection,version,file):
        with db(self.path) as c:o=self.get(c,collection,version)
        if enc(audit(source(file,o["source_sha256"])))!=enc(o["report"]):raise ValueError("Native replay mismatch")
        o["history_sha256"]=sha(enc(o["history"]))
        return o
    def mark(self,collection,version,file,position,status,note,expected_revision):
        pos(position);pos(expected_revision,0)
        if status not in ("checked","needs_review","deferred") or type(note)is not str or len(note)>500:raise ValueError("Invalid local mark")
        with db(self.path,True) as c:
            o=self.get(c,collection,version)
            if enc(audit(source(file,o["source_sha256"])))!=enc(o["report"]):raise ValueError("Native replay mismatch")
            if position>len(o["report"]["reading_order"]):raise ValueError("Invalid occurrence")
            rev=max((x["revision"] for x in o["history"] if x["position"]==position),default=0)
            if rev!=expected_revision:raise ValueError("Stale mark")
            c.execute("INSERT INTO reviews VALUES(?,?,?,?,?,?)",(collection,version,position,rev+1,status,note))
            self.seal(c)
        return {"position":position,"revision":rev+1,"status":status}
    def compare(self,collection,before,after,before_file,after_file):
        if before==after:raise ValueError("Distinct revisions required")
        a=self.review(collection,before,before_file);b=self.review(collection,after,after_file)
        x=a["report"]["reading_order"];y=b["report"]["reading_order"]
        return {"before":before,"after":after,"before_sha256":a["source_sha256"],"after_sha256":b["source_sha256"],"positions":[{"position":i+1,"before":x[i] if i<len(x) else None,"after":y[i] if i<len(y) else None} for i in range(max(len(x),len(y))) if i>=len(x) or i>=len(y) or x[i]!=y[i]],"before_manifest_resources":a["report"]["manifest_resources"],"after_manifest_resources":b["report"]["manifest_resources"]}
    def export(self,collection,version,file,expected_history_sha256,output):
        o=self.review(collection,version,file)
        if o["history_sha256"]!=pin(expected_history_sha256):raise ValueError("History digest mismatch")
        body={"schema":"foliolinks.review.v1","credit":CREDIT,"engine_sha256":engine_pin(),"record":o}
        fs={"review.json":enc(body),"report.html":render(body)}
        fs["SHA256SUMS"]="".join(f"{sha(b)}  {k}\n" for k,b in sorted(fs.items())).encode()
        b=io.BytesIO()
        with zipfile.ZipFile(b,"w") as z:
            for k,v in sorted(fs.items()):
                i=zipfile.ZipInfo(k,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v)
        with Path(output).open("xb") as f:f.write(b.getvalue())
        return {"archive_sha256":sha(b.getvalue()),"review_sha256":sha(fs["review.json"])}
def render(o):
    e=lambda x:html.escape(str(x),quote=True);r=o["record"];hist={x["position"]:x for x in r["history"]}
    rows="".join(f"<tr><td>{i}</td><td>{e(path)}</td><td>{e(hist.get(i,{}).get('status','unmarked'))}</td><td>{e(hist.get(i,{}).get('note',''))}</td></tr>" for i,path in enumerate(r["report"]["reading_order"],1))
    return ("<!doctype html><html lang=en><meta charset=utf-8><title>FolioLinks Review Studio</title><h1>Reading-order structural review</h1><p>"+e(CREDIT)+"</p><p>Metadata and local marks only; no book text or conformity claim.</p><p>"+e(r["collection"])+" v"+e(r["version"])+" | "+e(r["source_sha256"])+"</p><table><thead><tr><th>Position</th><th>Resource path</th><th>Local mark</th><th>Note</th></tr></thead><tbody>"+rows+"</tbody></table></html>").encode()
def verify(file,epub,expected_source_sha256):
    raw=source(epub,expected_source_sha256)
    with zipfile.ZipFile(file) as z:
        if sorted(z.namelist())!=["SHA256SUMS","report.html","review.json"] or any(i.file_size>32_000_000 for i in z.infolist()):raise ValueError("Invalid review packet")
        fs={k:z.read(k) for k in z.namelist()}
    if fs["SHA256SUMS"]!="".join(f"{sha(fs[k])}  {k}\n" for k in ["report.html","review.json"]).encode():raise ValueError("Manifest mismatch")
    o=parse(fs["review.json"])
    if type(o)is not dict or set(o)!={"schema","credit","engine_sha256","record"} or o["schema"]!="foliolinks.review.v1" or o["credit"]!=CREDIT or o["engine_sha256"]!=engine_pin():raise ValueError("Invalid packet")
    r=o["record"]
    if type(r)is not dict or set(r)!={"collection","version","parent","source_sha256","report","history","history_sha256"}:raise ValueError("Invalid record")
    name(r["collection"]);v=pos(r["version"]);p=r["parent"]
    if (v==1 and p is not None) or (v>1 and (type(p)is not int or not 1<=p<v)):raise ValueError("Invalid lineage")
    if r["source_sha256"]!=expected_source_sha256 or enc(audit(raw))!=enc(r["report"]):raise ValueError("Native source mismatch")
    if sha(enc(validate_history(r["report"],r["history"])))!=r["history_sha256"] or enc(o)!=fs["review.json"] or render(o)!=fs["report.html"]:raise ValueError("Review mismatch")
    return {"review_sha256":sha(fs["review.json"]),"source_sha256":expected_source_sha256,"occurrences":len(r["report"]["reading_order"])}
ACT=("import_epub","list","review","mark","compare","export")
def dispatch(s,a,x):
    if a not in ACT or type(x)is not dict:raise ValueError("Invalid action")
    return getattr(s,a)(**x)
ERRORS=(ValueError,TypeError,KeyError,OSError,sqlite3.Error,ET.ParseError,zipfile.BadZipFile,RuntimeError,NotImplementedError,RecursionError)
def serve(s,port):
    token=secrets.token_hex(32)
    def page(o):
        e=lambda x:html.escape(str(x),quote=True)
        x={"import_epub":{"collection":"sample","file":"legacy/EXAMPLE.epub","expected_sha256":"...","parent":None},"review":{"collection":"sample","version":1,"file":"legacy/EXAMPLE.epub"},"mark":{"collection":"sample","version":1,"file":"legacy/EXAMPLE.epub","position":1,"status":"checked","note":"Path inspected","expected_revision":0},"compare":{"collection":"sample","before":1,"after":2,"before_file":"legacy/EXAMPLE.epub","after_file":"revision.epub"},"export":{"collection":"sample","version":1,"file":"legacy/EXAMPLE.epub","expected_history_sha256":"...","output":"review.zip"}}
        forms="".join(f'<form method=post><h2>{a}</h2><input type=hidden name=action value="{a}"><input type=hidden name=token value="{token}"><textarea name=args rows=5 cols=75>{e(json.dumps(v))}</textarea><button>Submit</button></form>' for a,v in x.items())
        return ("<!doctype html><meta charset=utf-8><title>FolioLinks Review Studio</title><h1>FolioLinks Review Studio</h1><p>"+e(CREDIT)+"</p><pre>"+e(enc(o).decode())+"</pre>"+forms).encode()
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*_):pass
        def response(self,code,b):
            self.send_response(code);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Cache-Control","no-store");self.send_header("Content-Security-Policy","default-src 'none';form-action 'self';frame-ancestors 'none'");self.end_headers();self.wfile.write(b)
        def valid(self):return self.path=="/" and self.headers.get("Host")==f"127.0.0.1:{self.server.server_port}"
        def do_GET(self):
            if self.valid():self.response(200,page(s.list()))
            else:self.response(404,b"Held")
        def do_POST(self):
            try:
                if not self.valid() or self.headers.get("Origin")!=f"http://127.0.0.1:{self.server.server_port}":raise ValueError()
                n=int(self.headers["Content-Length"])
                if not 0<n<=65536:raise ValueError()
                f=parse_qs(self.rfile.read(n).decode(),strict_parsing=True,keep_blank_values=True,max_num_fields=3)
                if set(f)!={"action","token","args"} or any(len(v)!=1 for v in f.values()) or f["token"][0]!=token:raise ValueError()
                self.response(200,page(dispatch(s,f["action"][0],parse(f["args"][0]))))
            except ERRORS:self.response(400,b"Request held")
    with HTTPServer(("127.0.0.1",port),Handler) as svr:
        print(f"http://127.0.0.1:{svr.server_port}",flush=True);svr.serve_forever()
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--db",default="foliolinks.sqlite");s=p.add_subparsers(dest="cmd",required=True);a=s.add_parser("action");a.add_argument("name",choices=ACT);a.add_argument("args",type=Path);v=s.add_parser("verify");v.add_argument("packet");v.add_argument("epub");v.add_argument("source_sha256");b=s.add_parser("serve");b.add_argument("--port",type=int,default=8795);x=p.parse_args()
    try:
        if x.cmd=="verify":o=verify(x.packet,x.epub,x.source_sha256)
        else:
            app=Studio(x.db)
            if x.cmd=="serve":serve(app,x.port);return
            if x.args.stat().st_size>65536:raise ValueError("Action input too large")
            o=dispatch(app,x.name,parse(x.args.read_bytes()))
        print(enc(o).decode())
    except ERRORS:p.exit(2,"Request held: invalid source, metadata, mark, or local state\n")
if __name__=="__main__":main()
