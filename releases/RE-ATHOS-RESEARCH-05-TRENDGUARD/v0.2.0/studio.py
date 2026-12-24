"""Offline classroom trend investigation, with exact native fits and printable reports."""
import argparse,csv,html,io,json,hashlib,re,sys
from pathlib import Path
from fractions import Fraction as F
from trend import fit,rational
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def read(p):
    with p.open("rb") as f:b=f.read(100001)
    if len(b)>100000:raise ValueError("CSV exceeds 100000 bytes")
    return b
def analyze(raw):
    rows=list(csv.reader(io.StringIO(raw.decode("utf-8"),newline=""),strict=True))
    if not rows or rows[0]!=["series","x","y"]:raise ValueError("CSV header must be series,x,y")
    groups={}
    for row in rows[1:]:
        if len(row)!=3 or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}",row[0]):raise ValueError("invalid row")
        k,x,y=row
        for v in (x,y):
            if not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+|/[0-9]+)?",v):raise ValueError("expected integer, decimal or fraction")
            if abs(rational(v))>10**9:raise ValueError("coordinate magnitude exceeds 1e9")
        groups.setdefault(k,[]).append([x,y])
    if not 1<=len(groups)<=8 or any(not 3<=len(p)<=40 for p in groups.values()):raise ValueError("1–8 series with 3–40 observations each")
    results=[]
    for name,pts in groups.items():
        f=fit({"samples":pts}); points=[]; sensitivity=[]
        for i,(x,y) in enumerate(pts):
            result={"row":i+1,"x":str(F(x)),"y":str(F(y))}
            for m in ("least_squares","median_slope"):
                z=f[m];result[m+"_residual"]=str(F(y)-(F(z["slope"])*F(x)+F(z["intercept"])))
            points.append(result)
            reduced=pts[:i]+pts[i+1:]
            if len({F(p[0]) for p in reduced})<2: sensitivity.append({"omitted_row":i+1,"status":"undefined"});continue
            r=fit({"samples":reduced})
            sensitivity.append(dict(omitted_row=i+1,status="defined",**{m+"_slope_change":str(F(r[m]["slope"])-F(f[m]["slope"])) for m in ("least_squares","median_slope")}))
        results.append({"series":name,"native":f,"observations":points,"leave_one_out":sensitivity})
    return {"schema":"athos.trendguard.studio.v1","source_sha256":hashlib.sha256(raw).hexdigest(),"series":results}
def render(d):
    esc=lambda x:html.escape(str(x))
    s=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>TrendGuard Studio</title><style>body{font:16px system-ui;max-width:960px;margin:auto;padding:1rem;color:#18374a}table{border-collapse:collapse;width:100%}td,th{padding:.4rem;border:1px solid #aabaca;text-align:left}svg{display:block;width:100%;max-height:280px}section{break-inside:avoid}@media print{body{margin:0}}</style><h1>TrendGuard Studio</h1><p>Exact descriptive comparison; all observations retained.</p>']
    for g in d["series"]:
        s.append('<section><h2>'+esc(g["series"])+'</h2><table><thead><tr><th>Method</th><th>Slope</th><th>Intercept</th><th>Median absolute residual</th></tr></thead><tbody>')
        for m in ("least_squares","median_slope"):
            f=g["native"][m];s.append("<tr>"+''.join("<td>"+esc(v)+"</td>" for v in (m,f["slope"],f["intercept"],f["median_absolute_residual"]))+"</tr>")
        s.append('</tbody></table>')
        pts=[(F(p["x"]),F(p["y"])) for p in g["observations"]];lo,hi=min(x for x,y in pts),max(x for x,y in pts)
        lines=[(m,[(x,F(g["native"][m]["slope"])*x+F(g["native"][m]["intercept"])) for x in (lo,hi)]) for m in ("least_squares","median_slope")]
        ys=[y for x,y in pts]+[y for m,q in lines for x,y in q];bot,top=min(ys),max(ys);dy=top-bot or 1
        def xy(x,y):return float(35+530*(x-lo)/(hi-lo)),float(245-215*(y-bot)/dy)
        s.append('<svg role="img" aria-label="Scatter observations and fitted lines" viewBox="0 0 600 280"><rect x="35" y="30" width="530" height="215" fill="#eef4f7" stroke="#789"/>')
        for (m,q),color in zip(lines,("#d16b26","#176ca5")):
            (x1,y1),(x2,y2)=map(lambda p:xy(*p),q)
            s.append(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{color}" stroke-width="2"/>')
        for x,y in pts:
            a,b=xy(x,y);s.append(f'<circle cx="{a:.3f}" cy="{b:.3f}" r="4" fill="#18374a"/>')
        s.append('</svg><p>Orange: least squares; blue: median slope. Plot scaled to observed x and plotted y range; exact values below.</p><table><thead><tr><th>Row</th><th>x</th><th>y</th><th>Least-squares residual</th><th>Median-slope residual</th><th>LS omitted slope change</th><th>Median omitted slope change</th></tr></thead><tbody>')
        for p,q in zip(g["observations"],g["leave_one_out"]):
            vals=[p[k] for k in ("row","x","y","least_squares_residual","median_slope_residual")]+[q.get(m+"_slope_change","undefined") for m in ("least_squares","median_slope")]
            s.append("<tr>"+''.join("<td>"+esc(v)+"</td>" for v in vals)+"</tr>")
        s.append('</tbody></table></section>')
    s.append('<p>Source SHA256: '+esc(d["source_sha256"])+'</p><p>'+CREDIT+'</p></html>')
    return ''.join(s).encode()
def wire(x):return (json.dumps(x,indent=2,sort_keys=True)+"\n").encode()
def main():
    p=argparse.ArgumentParser(description=__doc__);q=p.add_subparsers(dest="cmd",required=True)
    for cmd in ("study","verify"):
        z=q.add_parser(cmd);z.add_argument("csv",type=Path);z.add_argument("folder",type=Path)
    a=p.parse_args()
    try:
        d=analyze(read(a.csv));files={"study.json":wire(d),"report.html":render(d)}
        if a.cmd=="study":
            a.folder.mkdir()
            for n,b in files.items():
                with (a.folder/n).open("xb") as f:f.write(b)
        else:
            if any((a.folder/n).read_bytes()!=b for n,b in files.items()):raise ValueError("study receipt or report differs")
        print(json.dumps({"series":len(d["series"]),"source_sha256":d["source_sha256"],"action":a.cmd},sort_keys=True))
    except (OSError,ValueError,TypeError,ZeroDivisionError,RecursionError,csv.Error) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
