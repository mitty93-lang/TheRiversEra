"""Create an offline fictional classroom text booklet in a bounded EPUB profile."""
from pathlib import Path
from html import escape
from xml.etree import ElementTree as ET
import argparse,hashlib,io,json,os,re,sys,tempfile,zipfile
from upstream.foliolinks import audit
SCHEMA="rivers.bookletforge.lesson.v1"
CREDIT="BookletForge Studio — Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
XHTML="http://www.w3.org/1999/xhtml"
ROOT=Path(__file__).resolve().parent
def sha(raw):return hashlib.sha256(raw).hexdigest()
def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError("duplicate field")
        out[k]=v
    return out
def fields(o,keys):
    if type(o) is not dict or set(o)!=set(keys):raise ValueError("unexpected fields")
def text(v,n):
    # Restrict to XML-safe printable text, literal paragraph text, no controls.
    if type(v) is not str or not 1<=len(v)<=n or not v.strip() or not v.isprintable() or any(ord(c) in (0xfffe,0xffff) for c in v):raise ValueError("invalid text")
    return v
def parse(raw):
    if len(raw)>65536:raise ValueError("source exceeds 64 KiB")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("invalid number")))
    fields(o,("schema","title","chapters","order"))
    if o["schema"]!=SCHEMA or type(o["chapters"]) is not list or not 1<=len(o["chapters"])<=12:raise ValueError("invalid booklet")
    text(o["title"],120);ids=set()
    for c in o["chapters"]:
        fields(c,("id","heading","paragraphs"))
        i=c["id"]
        if type(i) is not str or not re.fullmatch("chapter-[a-z][a-z0-9-]{0,25}",i) or i in ids:raise ValueError("invalid or duplicate chapter id")
        ids.add(i);text(c["heading"],120)
        if type(c["paragraphs"]) is not list or not 1<=len(c["paragraphs"])<=12:raise ValueError("1–12 paragraphs required")
        for p in c["paragraphs"]:text(p,1500)
    if type(o["order"]) is not list or any(type(x) is not str for x in o["order"]) or len(o["order"])!=len(ids) or set(o["order"])!=ids:raise ValueError("order must list each chapter exactly once")
    return o
def xml(s):return ('<?xml version="1.0" encoding="UTF-8"?>\n'+s+'\n').encode("utf-8")
def esc(v):return escape(v,quote=True)
def make(raw):
    o=parse(raw);by={c["id"]:c for c in o["chapters"]};title=esc(o["title"]);fid='urn:sha256:'+sha(raw)
    files={"META-INF/container.xml":xml('<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="EPUB/book.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')}
    for i in o["order"]:
        c=by[i];heading=esc(c["heading"]);ps="".join("<p>"+esc(p)+"</p>" for p in c["paragraphs"])
        files["EPUB/"+i+".xhtml"]=xml(f'<html xmlns="{XHTML}" xml:lang="en" lang="en"><head><title>{heading}</title></head><body><h1>{heading}</h1>{ps}</body></html>')
    nav="".join(f'<li><a href="{i}.xhtml">{esc(by[i]["heading"])}</a></li>' for i in o["order"])
    files["EPUB/nav.xhtml"]=xml(f'<html xmlns="{XHTML}" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en"><head><title>Contents</title></head><body><nav epub:type="toc" id="toc"><h1>Contents</h1><ol>{nav}</ol></nav></body></html>')
    manifest='<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'+''.join(f'<item id="{i}" href="{i}.xhtml" media-type="application/xhtml+xml"/>' for i in sorted(by))
    spine=''.join(f'<itemref idref="{i}"/>' for i in o["order"])
    files["EPUB/book.opf"]=xml(f'<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="book-id"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="book-id">{fid}</dc:identifier><dc:title>{title}</dc:title><dc:language>en</dc:language><dc:description>{esc(CREDIT)}</dc:description><meta property="dcterms:modified">2000-01-01T00:00:00Z</meta></metadata><manifest>{manifest}</manifest><spine>{spine}</spine></package>')
    bio=io.BytesIO()
    with zipfile.ZipFile(bio,"w") as z:
        def add(name,b,method):
            zi=zipfile.ZipInfo(name,(2000,1,1,0,0,0));zi.create_system=3;zi.external_attr=0o100644<<16;zi.compress_type=method
            z.writestr(zi,b,compress_type=method,compresslevel=9)
        add("mimetype",b"application/epub+zip",zipfile.ZIP_STORED)
        for k in sorted(files):add(k,files[k],zipfile.ZIP_DEFLATED)
    data=bio.getvalue()
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"check.epub";p.write_bytes(data);r=audit(p)
        if r["reading_order"]!=["EPUB/"+i+".xhtml" for i in o["order"]] or r["manifest_resources"]!=len(by)+1:raise ValueError("native reading order mismatch")
    return data
def read(path,limit):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:r=f.read(limit+1)
    if len(r)>limit:raise ValueError("file too large")
    return r
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);s=p.add_subparsers(dest="action",required=True)
    q=s.add_parser("build");q.add_argument("lesson");q.add_argument("output")
    q=s.add_parser("verify");q.add_argument("lesson");q.add_argument("book");q.add_argument("pin")
    a=p.parse_args()
    try:
        raw=read(a.lesson,65536);data=make(raw)
        if a.action=="build":
            path=Path(a.output)
            if path.suffix.lower()!='.epub':raise ValueError("EPUB output suffix required")
            with path.open("xb") as f:f.write(data)
            print(sha(data));return 0
        book=read(a.book,1048576)
        if sha(book)!=a.pin or data!=book:raise ValueError("book replay mismatch")
        print("Verified",a.pin);return 0
    except (ValueError,OSError,KeyError,TypeError,RecursionError,ET.ParseError,zipfile.BadZipFile) as e:
        print("BookletForge:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
