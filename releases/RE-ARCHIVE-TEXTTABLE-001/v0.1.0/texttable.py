"""Create and replay fictional classroom text-only CSV exchange packets."""
from pathlib import Path
from upstream.rowdocket import audit
import argparse,csv,hashlib,io,json,re,sys,unicodedata,zipfile
ROOT=Path(__file__).resolve().parent
SCHEMA="rivers.texttable.lesson.v1"
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(o):return (json.dumps(o,sort_keys=True,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii")
def unique(pairs):
    o={}
    for k,v in pairs:
        if k in o:raise ValueError("duplicate field")
        o[k]=v
    return o
def fields(o,keys):
    if type(o) is not dict or set(o)!=set(keys):raise ValueError("unexpected fields")
def cell(v,n,header=False):
    if type(v) is not str or len(v)>n or (header and (not v or v!=v.strip() or "\r" in v or "\n" in v)):raise ValueError("invalid text cell")
    if any(unicodedata.category(c).startswith("C") and c not in "\r\n" for c in v):raise ValueError("unsupported text control")
    if unicodedata.normalize("NFKC",v).lstrip().startswith(("=","+","-","@")):raise ValueError("formula-like leading character outside text-only profile")
    return v
def parse(raw):
    if len(raw)>65536:raise ValueError("lesson exceeds 64 KiB")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("invalid number")))
    fields(o,("schema","title","columns","rows"))
    if o["schema"]!=SCHEMA or type(o["columns"]) is not list or not 1<=len(o["columns"])<=8 or type(o["rows"]) is not list or not 1<=len(o["rows"])<=30:raise ValueError("invalid table bounds")
    title=cell(o["title"],120,True);cols=[cell(v,60,True) for v in o["columns"]]
    if len(set(v.casefold() for v in cols))!=len(cols):raise ValueError("duplicate column headings")
    rows=[]
    for r in o["rows"]:
        if type(r) is not list or len(r)!=len(cols):raise ValueError("rectangular rows required")
        rows.append([cell(v,500) for v in r])
    return title,cols,rows
def encode_csv(rows):
    return ("".join(",".join('"'+v.replace('"','""')+'"' for v in r)+"\r\n" for r in rows)).encode("utf-8")
def build(raw):
    title,cols,rows=parse(raw);expected=[cols,*rows];data=encode_csv(expected)
    info=audit(data)
    replay=list(csv.reader(io.StringIO(data.decode("utf-8"),newline=""),strict=True))
    if replay!=expected or info["records"]!=len(expected) or info["fields_per_record"]!=len(cols):raise ValueError("native roundtrip mismatch")
    report={"schema":"rivers.texttable.report.v1","title":title,"source_sha256":sha(raw),"csv_sha256":sha(data),"engine_sha256":sha(Path(__file__).read_bytes()),"rowdocket_sha256":sha((ROOT/"upstream/rowdocket.py").read_bytes()),"header_record":1,"data_rows":len(rows),"column_count":len(cols),"empty_cells":sum(v=="" for r in rows for v in r),"multiline_cells":sum("\r" in v or "\n" in v for r in rows for v in r),"roundtrip_exact":True,"native_structure":info,"credit":CREDIT}
    files={"lesson.json":raw,"table.csv":data,"report.json":canonical(report)}
    files["manifest.json"]=canonical({"schema":"rivers.texttable.files.v1","files":{k:sha(v) for k,v in sorted(files.items())}})
    bio=io.BytesIO()
    with zipfile.ZipFile(bio,"w") as z:
        for k,b in sorted(files.items()):
            i=zipfile.ZipInfo(k,(2000,1,1,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return bio.getvalue(),data
def read(path,limit):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:r=f.read(limit+1)
    if len(r)>limit:raise ValueError("file too large")
    return r
def exclusive(path,data,suffix):
    p=Path(path)
    if p.suffix.lower()!=suffix:raise ValueError("wrong output filename suffix")
    with p.open("xb") as f:f.write(data)
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);s=p.add_subparsers(dest="action",required=True)
    q=s.add_parser("build");q.add_argument("lesson");q.add_argument("output")
    for n in ("verify","export-csv"):
        q=s.add_parser(n);q.add_argument("lesson");q.add_argument("packet");q.add_argument("pin")
        if n=="export-csv":q.add_argument("output")
    a=p.parse_args()
    try:
        packet,data=build(read(a.lesson,65536))
        if a.action=="build":
            exclusive(a.output,packet,".zip");print(sha(packet));return 0
        prior=read(a.packet,1048576)
        if sha(prior)!=a.pin or prior!=packet:raise ValueError("packet replay mismatch")
        if a.action=="export-csv":exclusive(a.output,data,".csv");print(sha(data))
        else:print("Verified",a.pin)
        return 0
    except (ValueError,OSError,KeyError,TypeError,RecursionError,csv.Error) as e:
        print("TextTable:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
