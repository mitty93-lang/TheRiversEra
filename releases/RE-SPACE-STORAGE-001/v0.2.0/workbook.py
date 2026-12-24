"""Finite symbolic token ledger classroom worksheet."""
import argparse,csv,hashlib,html,io,json,re,sys,zipfile
from fractions import Fraction as F
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def sha(b):return hashlib.sha256(b).hexdigest()
def wire(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def pairs(xs):
    d={}
    for k,v in xs:
        if k in d:raise ValueError("duplicate key")
        d[k]=v
    return d
def read(path):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("regular input required")
    with p.open("rb") as f:b=f.read(32769)
    if len(b)>32768:raise ValueError("input limit")
    return b
def keys(x,expected):
    if type(x) is not dict or set(x)!=set(expected.split()):raise ValueError("invalid worksheet fields")
def integer(x,lo,hi):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("classroom integer limit")
    return x
def ident(x):
    if type(x) is not str or not re.fullmatch("[a-z][a-z0-9-]{0,31}",x):raise ValueError("invalid case label")
    return x
def efficiency(x):
    if type(x) is not str or x not in ("1","3/4","1/2"):raise ValueError("choose a classroom fraction")
    return F(x)
def result(raw):
    x=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs);keys(x,"schema turns cases")
    if x["schema"]!="eclipsebuffer.classroom.v2":raise ValueError("unknown schema")
    turns=x["turns"]
    if type(turns)is not list or not 2<=len(turns)<=8:raise ValueError("2–8 abstract turns required")
    for t in turns:
        keys(t,"given requested");integer(t["given"],0,9);integer(t["requested"],0,9)
    cs=x["cases"]
    if type(cs)is not list or not 1<=len(cs)<=12:raise ValueError("1–12 cases required")
    rows=[];seen=set()
    for c in cs:
        keys(c,"label initial limit credited_fraction");label=ident(c["label"])
        if label in seen:raise ValueError("duplicate case label")
        seen.add(label);initial=integer(c["initial"],0,20);limit=integer(c["limit"],0,20);fraction=efficiency(c["credited_fraction"])
        if initial>limit:raise ValueError("initial value exceeds limit")
        state=F(initial);records=[];uncredited=F(0);flags=[]
        for i,t in enumerate(turns,1):
            credited=fraction*t["given"];uncredited+=t["given"]-credited
            final=state+credited-t["requested"]
            tag="below-zero" if final<0 else "above-limit" if final>limit else "within"
            if tag!="within":flags.append(i)
            records.append({"turn":i,"start":str(state),"credited":str(credited),"requested":t["requested"],"end":str(final),"status":tag})
            state=final
        rows.append({"label":label,"case":c,"all_within":not flags,"returns_to_initial":state==initial,"ending_tokens":str(state),"uncredited_tokens":str(uncredited),"flagged_turns":flags,"turns":records})
    out={"schema":"eclipsebuffer.classroom.report.v2","credit":CREDIT,"worksheet_sha256":sha(raw),"turns":turns,"cases":rows}
    out["receipt_sha256"]=sha(wire(out));return out
def packet(raw):
    r=result(raw);buf=io.StringIO(newline="");w=csv.writer(buf,lineterminator="\n");w.writerow(["label","all_within","returns_to_initial","ending_tokens","uncredited_tokens","flagged_turns"])
    rows=[]
    for a in r["cases"]:
        row=[a["label"],str(a["all_within"]).lower(),str(a["returns_to_initial"]).lower(),a["ending_tokens"],a["uncredited_tokens"],";".join(map(str,a["flagged_turns"]))];w.writerow(row);rows.append("<tr>"+"".join("<td>"+html.escape(v)+"</td>" for v in row)+"</tr>")
    page=("<!doctype html><html lang=en><meta charset=utf-8><title>EclipseBuffer classroom worksheet</title><style>body{font:16px system-ui;max-width:950px;margin:30px auto}table{border-collapse:collapse}td,th{padding:8px;border:1px solid #777}</style><h1>Fictional symbolic token ledger</h1><p>Declared turns "+html.escape(str(r["turns"]))+".</p><table><tr><th>Case</th><th>All within</th><th>Returns to start</th><th>Ending tokens</th><th>Uncredited tokens</th><th>Flagged turns</th></tr>"+"".join(rows)+"</table><p>All values are mathematical classroom tokens.</p><footer>"+CREDIT+"</footer></html>").encode()
    fs={"worksheet.json":raw,"report.json":wire(r),"summary.csv":buf.getvalue().encode(),"report.html":page};fs["SHA256SUMS"]="".join(f"{sha(v)}  {k}\n" for k,v in sorted(fs.items())).encode();z=io.BytesIO()
    with zipfile.ZipFile(z,"w") as f:
        for k,v in sorted(fs.items()):
            i=zipfile.ZipInfo(k,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;f.writestr(i,v)
    return z.getvalue()
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("mode",choices=("report","export","verify"));p.add_argument("worksheet");p.add_argument("archive",nargs="?");a=p.parse_args()
    try:
        raw=read(a.worksheet)
        if a.mode=="report":
            if a.archive:raise ValueError("report needs no archive")
            print(wire(result(raw)).decode(),end="");return
        if not a.archive:raise ValueError("archive path required")
        b=packet(raw);q=Path(a.archive)
        if a.mode=="export":
            with q.open("xb") as f:f.write(b)
        elif q.is_symlink() or not q.is_file() or q.stat().st_size!=len(b) or q.read_bytes()!=b:raise ValueError("archive mismatch")
        print(wire({"archive_sha256":sha(b),"mode":a.mode}).decode(),end="")
    except (ValueError,TypeError,KeyError,OverflowError,RecursionError,OSError,AssertionError):p.exit(2,"Worksheet rejected: invalid classroom data or archive mismatch\n")
if __name__=="__main__":main()
