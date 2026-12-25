"""Invented classroom CSV logical record and physical line boundary worksheets."""
import csv,argparse,hashlib,io,json,re,sys,zipfile
from fractions import Fraction as F
from pathlib import Path
from upstream.rowdocket import audit
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="rivers.rowboundarycards.lesson.v1"
MAX_PACKET=8*1024*1024
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,indent=2)+"\n").encode()
def pairs(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def fields(o,keys):
    if type(o) is not dict or set(o)!=set(keys.split()):raise ValueError("unexpected fields")
def ident(v):return type(v) is str and re.fullmatch("[a-z][a-z0-9-]{0,31}",v) is not None
def read(p,limit):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError("file too large")
    return b
def cell(v):
    if type(v) is not str or len(v)>96 or any((ord(c)<32 and c not in "\r\n") or ord(c)==127 for c in v):raise ValueError("invalid fictional cell")
    if v.replace("\r\n","").count("\r") or v.replace("\r\n","").count("\n"):raise ValueError("embedded line breaks must be CRLF")
    return v
def encoding(rows,style,final):
    out=io.StringIO(newline="")
    csv.writer(out,lineterminator="\r\n",quoting=csv.QUOTE_ALL if style=="all" else csv.QUOTE_MINIMAL).writerows(rows)
    txt=out.getvalue()
    if not final:
        txt=txt[:-2]
        # A single empty field is quoted by csv.writer, even in minimal mode.
    raw=txt.encode("utf-8")
    native=audit(raw)
    if native["records"]!=len(rows) or native["fields_per_record"]!=len(rows[0]):raise ArithmeticError("record mismatch")
    return {"style":style,"literal_json_string":json.dumps(txt,ensure_ascii=True),"native":native}
def evaluate(raw):
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title cases")
    title=o["title"]
    if o["schema"]!=SCHEMA or type(title) is not str or not 1<=len(title)<=120 or title!=title.strip() or not title.isprintable():raise ValueError("invalid lesson")
    if type(o["cases"]) is not list or not 1<=len(o["cases"])<=16:raise ValueError("1-16 cases")
    seen=set();cases=[]
    for c in o["cases"]:
        fields(c,"id rows final_crlf");k,rs,final=c["id"],c["rows"],c["final_crlf"]
        if not ident(k) or k in seen or type(final) is not bool or type(rs) is not list or not 1<=len(rs)<=12 or any(type(r) is not list or not 1<=len(r)<=8 for r in rs) or len({len(r) for r in rs})!=1:raise ValueError("unique id, 1-12 rectangular rows and 1-8 fields required")
        seen.add(k);rs=[[cell(v) for v in r] for r in rs]
        if rs[0][0].startswith("\ufeff"):raise ValueError("leading BOM is excluded")
        cases.append({"id":k,"final_crlf":final,"encodings":[encoding(rs,s,final) for s in ("minimal","all")]})
    return {"schema":"rivers.rowboundarycards.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"cases":cases}
def bundle(raw):
    r=evaluate(raw);q=[r["title"],CREDIT,"",r"The following displays use literal JSON string escaping: \r and \n stand for CR and LF. Count logical records, field counts, and original physical line ranges for each encoding."]
    a=[r["title"]+" - answer key",CREDIT]
    for row in r["cases"]:
        for mode in row["encodings"]:
            q.extend([row["id"]+" / "+mode["style"],mode["literal_json_string"],"record count ____; columns ____; line spans ____"])
            a.append(row["id"]+" / "+mode["style"]+": "+str(mode["native"]))
    files={"lesson.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
    files["manifest.json"]=enc({"files":{k:sha(v) for k,v in sorted(files.items())}})
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for k,v in sorted(files.items()):
            i=zipfile.ZipInfo(k,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    packet=out.getvalue()
    if len(packet)>MAX_PACKET:raise ValueError("packet exceeds shared 8 MiB bound")
    return packet
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="cmd",required=True)
    b=s.add_parser("build");b.add_argument("source");b.add_argument("packet",type=Path)
    v=s.add_parser("verify");v.add_argument("source");v.add_argument("packet",type=Path);v.add_argument("pin")
    a=p.parse_args()
    try:
        packet=bundle(read(a.source,65536))
        if a.cmd=="build":
            if a.packet.suffix.lower()!=".zip":raise ValueError("ZIP output required")
            with a.packet.open("xb") as f:f.write(packet)
            print(sha(packet))
        else:
            existing=read(a.packet,MAX_PACKET)
            if sha(existing)!=a.pin or existing!=packet:raise ValueError("exact replay mismatch")
            print("Verified",a.pin)
        return 0
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RecursionError) as e:
        print("RowBoundaryCards:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
