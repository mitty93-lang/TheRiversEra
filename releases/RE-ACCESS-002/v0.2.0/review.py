"""Educational color-token revision comparison, no recommendations or conformance claim."""
import argparse,csv,hashlib,html,io,json,sys,unicodedata,zipfile
from pathlib import Path
from legacy.contrastweave import audit,duplicate_safe
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def sha(b):return hashlib.sha256(b).hexdigest()
def wire(x):return (json.dumps(x,ensure_ascii=True,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local input required")
    with p.open("rb") as f:b=f.read(131073)
    if len(b)>131072:raise ValueError("input exceeds 128 KiB")
    return b
def reject(v):raise ValueError("nonfinite input")
def snapshot(b):
    doc=json.loads(b.decode("utf-8-sig"),object_pairs_hook=duplicate_safe,parse_constant=reject)
    if type(doc)is not dict:raise ValueError("expected manifest")
    for k,n in [("tokens",64),("pairs",64),("themes",8)]:
        value=doc.get(k,{})
        if type(value)not in (dict,list) or len(value)>n:raise ValueError("workshop input limit")
    result=audit(doc)
    pairs={x["id"]:x for x in doc["pairs"]}
    themes={"default":{},**doc.get("themes",{})}
    cells={}
    for t in result["themes"]:
        theme=t["theme"];palette=doc["tokens"]|themes[theme]
        for row in t["pairs"]:
            pair=pairs[row["id"]];role={k:pair.get(k) for k in ("foreground","background","canvas","rule")};colors={k:(palette[v].upper() if v is not None else None) for k,v in role.items() if k!="rule"}
            cells[theme,row["id"]]={"declaration":role,"colors":colors,"measurement":row}
    return result,cells
def compare(a,b):
    ba,old=snapshot(a);bb,new=snapshot(b);rows=[];counts={}
    for theme,pair in sorted(set(old)|set(new)):
        x=old.get((theme,pair));y=new.get((theme,pair));direction=None;transition=None
        if x is None:kind="added"
        elif y is None:kind="removed"
        elif x["declaration"]!=y["declaration"]:kind="declaration-changed"
        else:
            kind="same-declaration"
            xm,ym=x["measurement"],y["measurement"]
            direction="higher" if ym["ratio"]>xm["ratio"] else "lower" if ym["ratio"]<xm["ratio"] else "same"
            transition=("met" if xm["passes"] else "below")+"-to-"+("met" if ym["passes"] else "below")
        counts[kind]=counts.get(kind,0)+1
        rows.append({"theme":theme,"pair":pair,"before":x,"after":y,"alignment":kind,"ratio_direction":direction,"threshold_transition":transition})
    out={"schema":"contrastweave.revision-review.v1","credit":CREDIT,"before_sha256":sha(a),"after_sha256":sha(b),"before_native":ba,"after_native":bb,"alignment_counts":counts,"comparisons":rows}
    out["receipt_sha256"]=sha(wire(out));return out
def protect(x):
    return "'"+x if isinstance(x,str) and unicodedata.normalize("NFKC",x).lstrip().startswith(("=","+","-","@")) else x
def flat(row):
    old,new=row["before"],row["after"]
    def get(x,k):return x["measurement"][k] if x else None
    return [row["theme"],row["pair"],row["alignment"],get(old,"rule"),get(old,"display_ratio"),get(old,"passes"),get(new,"rule"),get(new,"display_ratio"),get(new,"passes"),row["ratio_direction"],row["threshold_transition"]]
HEAD=["Theme","Pair","Alignment","Before rule","Before ratio","Before threshold met","After rule","After ratio","After threshold met","Ratio direction","Threshold transition"]
def packet(a,b):
    r=compare(a,b);buf=io.StringIO(newline="");w=csv.writer(buf,lineterminator="\n");w.writerow(HEAD);lines=[]
    for row in r["comparisons"]:
        values=flat(row);w.writerow([protect(v) if i<2 else v for i,v in enumerate(values)])
        lines.append("<tr><th scope=row>"+html.escape(row["theme"]+" / "+row["pair"])+"</th>"+"".join("<td>"+html.escape("Unavailable" if v is None else str(v))+"</td>" for v in values[2:])+"</tr>")
    page=("<!doctype html><html lang=en><meta charset=utf-8><title>Color-token revision review</title><style>body{font:16px system-ui;margin:2rem}table{border-collapse:collapse}td,th{padding:.4rem;border:1px solid #777}</style><main><h1>Color-token revision review</h1><p>Declared pair measurements only; no rendered-screen or conformance assessment.</p><table><caption>Two declared snapshots by exact theme and pair</caption><thead><tr><th scope=col>Theme / pair</th>"+"".join("<th scope=col>"+html.escape(v)+"</th>" for v in HEAD[2:])+"</tr></thead><tbody>"+"".join(lines)+"</tbody></table><p>"+CREDIT+"</p></main></html>").encode()
    files={"before.json":a,"after.json":b,"review.json":wire(r),"summary.csv":buf.getvalue().encode(),"review.html":page}
    files["SHA256SUMS"]="".join(f"{sha(v)}  {k}\n" for k,v in sorted(files.items())).encode()
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for k,v in sorted(files.items()):
            info=zipfile.ZipInfo(k,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,v)
    return out.getvalue()
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("mode",choices=("report","export","verify"));p.add_argument("before");p.add_argument("after");p.add_argument("archive",nargs="?");args=p.parse_args()
    try:
        a,b=read(args.before),read(args.after)
        if args.mode=="report":
            if args.archive:raise ValueError("report needs no archive")
            print(wire(compare(a,b)).decode(),end="");return
        if not args.archive:raise ValueError("archive required")
        data=packet(a,b);p=Path(args.archive)
        if args.mode=="export":
            with p.open("xb") as f:f.write(data)
        elif p.is_symlink() or not p.is_file() or p.stat().st_size!=len(data) or p.read_bytes()!=data:raise ValueError("archive mismatch")
        print(wire({"archive_sha256":sha(data),"mode":args.mode}).decode(),end="")
    except (ValueError,TypeError,KeyError,OverflowError,RecursionError,OSError):p_error="Contrast review rejected: invalid data or archive mismatch\n";sys.stderr.write(p_error);sys.exit(2)
if __name__=="__main__":main()
