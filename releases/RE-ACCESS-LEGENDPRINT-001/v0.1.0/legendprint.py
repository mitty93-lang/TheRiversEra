"""Offline fictional classroom color-independent legend card authoring."""
from pathlib import Path
from html import escape
import argparse,hashlib,io,json,re,sys,zipfile
from upstream.contrastweave import audit
ROOT=Path(__file__).resolve().parent
SCHEMA="rivers.legendprint.lesson.v1"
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
    if type(v) is not str or not 1<=len(v)<=n or v!=v.strip() or not v.isprintable():raise ValueError("invalid printable label")
    return v
def hexcolor(v):
    if type(v) is not str or not re.fullmatch(r"#[0-9a-fA-F]{6}",v):raise ValueError("opaque #RRGGBB required")
    return v.lower()
def parse(raw):
    if len(raw)>32768:raise ValueError("source exceeds 32 KiB")
    obj=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("invalid number")))
    fields(obj,("schema","title","cards"))
    if obj["schema"]!=SCHEMA or type(obj["cards"]) is not list or not 2<=len(obj["cards"])<=8:raise ValueError("2–8 cards required")
    text(obj["title"],120);ids=set();labels=set();cards=[]
    for c in obj["cards"]:
        fields(c,("code","label","description","swatch","proposed_ink"))
        code=c["code"];label=text(c["label"],60);desc=text(c["description"],240)
        if type(code) is not str or not re.fullmatch("[A-H]",code) or code in ids or label.casefold() in labels:raise ValueError("unique letter code A–H and distinct label required")
        ids.add(code);labels.add(label.casefold());cards.append({"code":code,"label":label,"description":desc,"swatch":hexcolor(c["swatch"]),"proposed_ink":hexcolor(c["proposed_ink"])})
    return obj["title"],cards
def contrast(ink,bg):
    return audit({"tokens":{"ink":ink,"bg":bg},"pairs":[{"id":"pair","foreground":"ink","background":"bg","rule":"aa-text"}]})["themes"][0]["pairs"][0]
def analyze(raw):
    title,cards=parse(raw);results=[]
    for c in cards:
        proposed=contrast(c["proposed_ink"],c["swatch"]);black=contrast("#000000",c["swatch"]);white=contrast("#ffffff",c["swatch"])
        chosen,measured=("#000000",black) if black["ratio"]>=white["ratio"] else ("#ffffff",white)
        results.append({**c,"proposed_ratio":proposed["ratio"],"proposed_passes":proposed["passes"],"black_ratio":black["ratio"],"white_ratio":white["ratio"],"chosen_ink":chosen,"chosen_ratio":measured["ratio"],"chosen_passes":measured["passes"]})
    return {"schema":"rivers.legendprint.report.v1","title":title,"source_sha256":sha(raw),"engine_sha256":sha(Path(__file__).read_bytes()),"contrastweave_sha256":sha((ROOT/"upstream/contrastweave.py").read_bytes()),"credit":CREDIT,"cards":results}
def render(r):
    e=escape
    style="body{background:white;color:black;font:18px/1.5 system-ui,sans-serif;margin:2rem;max-width:960px} .cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem;list-style:none;padding:0}.card{border:2px solid black;padding:1rem;break-inside:avoid}.swatch{border:2px solid black;padding:.4rem;font-weight:bold} .details{font-size:.9rem} @media print{body{margin:0;font-size:12pt}.cards{display:block}.card{margin-bottom:1rem}.swatch{color:black!important;background:white!important}}"
    cards=[]
    for c in r["cards"]:
        label=e(c["label"]);desc=e(c["description"]);code=c["code"];status="meets" if c["proposed_passes"] else "below"
        cards.append(f'<li class="card"><h2>{code} — {label}</h2><div class="swatch" style="background-color:{c["swatch"]};color:{c["chosen_ink"]}">{code}</div><p>{desc}</p><p class="details">Color {c["swatch"]}; proposed text {c["proposed_ink"]}: {c["proposed_ratio"]:.2f}:1 ({status} 4.5 reference). Displayed text {c["chosen_ink"]}: {c["chosen_ratio"]:.2f}:1.</p></li>')
    return (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(r["title"])}</title><style>{style}</style></head><body><main><h1>{e(r["title"])}</h1><p>Each card is identified by its letter and text; color is supplementary.</p><ul class="cards">{"".join(cards)}</ul></main><footer>{e(CREDIT)}</footer></body></html>\n').encode("utf-8")
def bundle(raw):
    r=analyze(raw);files={"lesson.json":raw,"report.json":canonical(r),"cards.html":render(r)}
    files["manifest.json"]=canonical({"schema":"rivers.legendprint.files.v1","files":{k:sha(v) for k,v in sorted(files.items())}})
    bio=io.BytesIO()
    with zipfile.ZipFile(bio,"w") as z:
        for k,b in sorted(files.items()):
            i=zipfile.ZipInfo(k,(2000,1,1,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return bio.getvalue()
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
        data=bundle(read(a.lesson,32768))
        if a.action=="build":
            path=Path(a.output)
            if path.suffix.lower()!=".zip":raise ValueError("ZIP output suffix required")
            with path.open("xb") as f:f.write(data)
            print(sha(data));return 0
        existing=read(a.packet,1048576)
        if sha(existing)!=a.pin or existing!=data:raise ValueError("packet replay mismatch")
        print("Verified",a.pin);return 0
    except (ValueError,OSError,KeyError,TypeError,RecursionError) as e:
        print("LegendPrint:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
