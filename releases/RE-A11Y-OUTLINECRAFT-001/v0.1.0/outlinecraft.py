"""Fictional classroom lesson heading repair and semantic navigation authoring."""
from pathlib import Path
from html import escape
import argparse,hashlib,io,json,re,sys,zipfile
from upstream.outlineproof import outline
ROOT=Path(__file__).resolve().parent
SCHEMA="rivers.outlinecraft.lesson.v1"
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
def text(v,n):
    if type(v) is not str or not 1<=len(v)<=n or v!=v.strip() or not v.isprintable():raise ValueError("invalid printable text")
    return v
def depth(v):
    if type(v) is not int or not 2<=v<=6:raise ValueError("heading level 2–6 required")
    return v
def parse(raw):
    if len(raw)>65536:raise ValueError("lesson exceeds 64 KiB")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("invalid number")))
    fields(o,("schema","title","sections","repairs"))
    if o["schema"]!=SCHEMA or type(o["sections"]) is not list or not 1<=len(o["sections"])<=24 or type(o["repairs"]) is not list or len(o["repairs"])>24:raise ValueError("invalid lesson")
    text(o["title"],120);ids=set()
    for s in o["sections"]:
        fields(s,("id","heading","level","paragraphs"))
        i=s["id"]
        if type(i) is not str or not re.fullmatch("section-[a-z][a-z0-9-]{0,25}",i) or i in ids:raise ValueError("invalid/duplicate section id")
        ids.add(i);text(s["heading"],120);depth(s["level"])
        if type(s["paragraphs"]) is not list or not 1<=len(s["paragraphs"])<=8:raise ValueError("1–8 paragraphs required")
        for p in s["paragraphs"]:text(p,1000)
    fixes={}
    for r in o["repairs"]:
        fields(r,("id","level"));i=r["id"];d=depth(r["level"])
        if type(i) is not str or i not in ids or i in fixes:raise ValueError("unknown/duplicate repair id")
        fixes[i]=d
    before=o["sections"];after=[{**s,"level":fixes.get(s["id"],s["level"])} for s in before]
    prev=1
    for s in after:
        if s["level"]>prev+1:raise ValueError("corrected outline still skips a descending level")
        prev=s["level"]
    changes=[{"id":s["id"],"before_level":s["level"],"after_level":t["level"]} for s,t in zip(before,after) if s["level"]!=t["level"]]
    if len(changes)!=len(fixes):raise ValueError("repair must actually change each declared level")
    return o["title"],before,after,changes
def tree(sections):
    root=[];stack=[]
    for s in sections:
        while stack and stack[-1][0]>=s["level"]:stack.pop()
        obj={"id":s["id"],"heading":s["heading"],"level":s["level"],"children":[]}
        (stack[-1][1]["children"] if stack else root).append(obj);stack.append((s["level"],obj))
    return root
def links(nodes):
    return "<ol>"+"".join(f'<li><a href="#{n["id"]}">{escape(n["heading"])}</a>'+ (links(n["children"]) if n["children"] else "")+"</li>" for n in nodes)+"</ol>"
def render(title,sections,corrected):
    nav=links(tree(sections)) if corrected else links([{"id":s["id"],"heading":s["heading"],"children":[]} for s in sections])
    body="\n".join(f'<h{s["level"]} id="{s["id"]}">{escape(s["heading"])}</h{s["level"]}>\n'+"".join("<p>"+escape(p)+"</p>\n" for p in s["paragraphs"]) for s in sections)
    return (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><style>body{{font:18px/1.6 system-ui,sans-serif;max-width:800px;margin:2rem;color:black;background:white}}a:focus{{outline:3px solid black}}nav{{border:1px solid;padding:1rem}}@media print{{nav{{display:none}}}}</style></head><body><a href="#lesson-main">Skip to lesson</a><main id="lesson-main" tabindex="-1"><h1>{escape(title)}</h1>\n<nav aria-label="Lesson contents">{nav}</nav>\n{body}</main><footer>{escape(CREDIT)}</footer></body></html>\n').encode("utf-8")
def build(raw):
    title,before,after,changes=parse(raw);a=render(title,before,False);b=render(title,after,True)
    audit_a,audit_b=outline(a),outline(b)
    if audit_b["warning_count"] or audit_b["level_one_count"]!=1 or audit_b["heading_count"]!=len(after)+1:raise ValueError("native corrected outline check failed")
    report={"schema":"rivers.outlinecraft.report.v1","title":title,"source_sha256":sha(raw),"engine_sha256":sha(Path(__file__).read_bytes()),"outlineproof_sha256":sha((ROOT/"upstream/outlineproof.py").read_bytes()),"changes":changes,"before":audit_a,"after":audit_b,"navigation":tree(after),"credit":CREDIT}
    files={"lesson.json":raw,"before.html":a,"after.html":b,"report.json":canonical(report)}
    files["manifest.json"]=canonical({"schema":"rivers.outlinecraft.files.v1","files":{k:sha(v) for k,v in sorted(files.items())}})
    f=io.BytesIO()
    with zipfile.ZipFile(f,"w") as z:
        for k,v in sorted(files.items()):
            i=zipfile.ZipInfo(k,(2000,1,1,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return f.getvalue()
def read(path,limit):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:r=f.read(limit+1)
    if len(r)>limit:raise ValueError("file too large")
    return r
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);s=p.add_subparsers(dest="action",required=True)
    q=s.add_parser("build");q.add_argument("lesson");q.add_argument("output")
    q=s.add_parser("verify");q.add_argument("lesson");q.add_argument("packet");q.add_argument("pin")
    a=p.parse_args()
    try:
        packet=build(read(a.lesson,65536))
        if a.action=="build":
            dest=Path(a.output)
            if dest.suffix.lower()!=".zip":raise ValueError("ZIP output required")
            with dest.open("xb") as f:f.write(packet)
            print(sha(packet));return 0
        existing=read(a.packet,1048576)
        if sha(existing)!=a.pin or existing!=packet:raise ValueError("packet replay mismatch")
        print("Verified",a.pin);return 0
    except (ValueError,OSError,TypeError,KeyError,RecursionError) as e:
        print("OutlineCraft:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
