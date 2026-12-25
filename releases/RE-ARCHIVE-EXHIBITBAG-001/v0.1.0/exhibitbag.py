"""Build and restore fictional classroom plain-text BagIt exhibit archives."""
from pathlib import Path
import argparse,hashlib,io,json,re,sys,tempfile,unicodedata,zipfile,zlib
from upstream.bagdocket import audit
ROOT=Path(__file__).resolve().parent
SCHEMA="rivers.exhibitbag.lesson.v1"
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SOURCE="data/lesson.json"
INPUT_LIMIT=65536
BAG_LIMIT=1048576
def sha(b):return hashlib.sha256(b).hexdigest()
def unique(pairs):
    o={}
    for k,v in pairs:
        if k in o:raise ValueError("duplicate field")
        o[k]=v
    return o
def fields(o,keys):
    if type(o) is not dict or set(o)!=set(keys):raise ValueError("unexpected fields")
def text(v,n,title=False):
    if type(v) is not str or not 1<=len(v)<=n or not v.strip():raise ValueError("invalid text")
    if title and (v!=v.strip() or len(v.splitlines())!=1 or "\r" in v or "\n" in v):raise ValueError("invalid title")
    if any(unicodedata.category(c).startswith("C") and c not in "\r\n\t" for c in v) or (title and "\t" in v):raise ValueError("unsupported control")
    return v
def parse(raw):
    if len(raw)>INPUT_LIMIT:raise ValueError("source exceeds 64 KiB")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("invalid number")))
    fields(o,("schema","title","exhibits"))
    if o["schema"]!=SCHEMA or type(o["exhibits"]) is not list or not 1<=len(o["exhibits"])<=16:raise ValueError("invalid classroom lesson")
    title=text(o["title"],120,True);items={}
    for item in o["exhibits"]:
        fields(item,("id","text"));i=item["id"]
        if type(i) is not str or not re.fullmatch("exhibit-[a-z][a-z0-9-]{0,25}",i) or i in items:raise ValueError("invalid or duplicate exhibit id")
        items[i]=text(item["text"],3000).encode("utf-8")
    return title,items
def sums(files):
    return "".join(f"{sha(v)}  {k}\n" for k,v in sorted(files.items())).encode("ascii")
def build(raw):
    title,items=parse(raw)
    payload={SOURCE:raw,**{"data/"+i+".txt":v for i,v in items.items()}}
    oxum=f"{sum(map(len,payload.values()))}.{len(payload)}"
    tags={"bagit.txt":b"BagIt-Version: 1.0\nTag-File-Character-Encoding: UTF-8\n","manifest-sha256.txt":sums(payload),"bag-info.txt":f"External-Description: {title}\nPayload-Oxum: {oxum}\n".encode("utf-8")}
    files={**payload,**tags,"tagmanifest-sha256.txt":sums(tags)}
    f=io.BytesIO()
    with zipfile.ZipFile(f,"w") as z:
        for name,b in sorted(files.items()):
            i=zipfile.ZipInfo(name,(2000,1,1,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;i.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    data=f.getvalue()
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"check.zip";p.write_bytes(data);r=audit(p)
    if r["computed_oxum"]!=oxum or r["declared_oxum"]!=oxum or r["verified_files"]!=len(payload):raise ValueError("native payload verification mismatch")
    return data
def read(path,limit):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:r=f.read(limit+1)
    if len(r)>limit:raise ValueError("file exceeds limit")
    return r
def verify(data,pin):
    if not re.fullmatch("[0-9a-f]{64}",pin) or sha(data)!=pin:raise ValueError("archive pin mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        members=z.infolist()
        if not 6<=len(members)<=21 or len({i.filename for i in members})!=len(members):raise ValueError("unexpected member inventory")
        item=z.getinfo(SOURCE)
        if item.file_size>INPUT_LIMIT or item.is_dir() or item.flag_bits&1:raise ValueError("invalid source member")
        with z.open(item) as f:raw=f.read(INPUT_LIMIT+1)
    if len(raw)>INPUT_LIMIT or build(raw)!=data:raise ValueError("exact archive replay mismatch")
    return raw,parse(raw)[1]
def exclusive(path,data,suffix):
    p=Path(path)
    if p.suffix.lower()!=suffix:raise ValueError("wrong output suffix")
    with p.open("xb") as f:f.write(data)
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);s=p.add_subparsers(dest="action",required=True)
    q=s.add_parser("build");q.add_argument("lesson");q.add_argument("output")
    for n in ("verify","restore-lesson","export-exhibit"):
        q=s.add_parser(n);q.add_argument("bag");q.add_argument("pin")
        if n=="export-exhibit":q.add_argument("id")
        if n!="verify":q.add_argument("output")
    a=p.parse_args()
    try:
        if a.action=="build":
            data=build(read(a.lesson,INPUT_LIMIT));exclusive(a.output,data,".zip");print(sha(data));return 0
        raw,items=verify(read(a.bag,BAG_LIMIT),a.pin)
        if a.action=="restore-lesson":exclusive(a.output,raw,".json");print(sha(raw))
        elif a.action=="export-exhibit":
            if a.id not in items:raise ValueError("unknown exhibit id")
            exclusive(a.output,items[a.id],".txt");print(sha(items[a.id]))
        else:print("Verified",a.pin)
        return 0
    except (ValueError,OSError,TypeError,KeyError,RecursionError,zipfile.BadZipFile,RuntimeError,NotImplementedError,EOFError,zlib.error) as e:
        print("ExhibitBag:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
