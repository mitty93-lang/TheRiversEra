"""Classroom ordinal agreement across paired abstract observations."""
import argparse,csv,hashlib,html,io,itertools,json,re
from decimal import Decimal,localcontext
from fractions import Fraction as F
from pathlib import Path
from rankaudit import result,ranks,num,unique
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def enc(o):return (json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def read(path):
    with path.open("rb") as f:b=f.read(65537)
    if len(b)>65536:raise ValueError("lesson exceeds 64 KiB")
    return b,json.loads(b,object_pairs_hook=unique)
def sign(x):return (x>0)-(x<0)
def agreement(pairs):
    if type(pairs)is not list or not 2<=len(pairs)<=40:raise ValueError("expected 2–40 paired abstract observations")
    if any(type(x)is not list or len(x)!=2 for x in pairs):raise ValueError("expected paired decimal strings")
    x,y=zip(*[tuple(map(num,p)) for p in pairs]);n=len(x)
    rx,xt=ranks(x);ry,yt=ranks(y)
    # Independent average rank by direct comparison, instead of sorted native grouping.
    for vals,rr in ((x,rx),(y,ry)):
        if rr!=[2+2*sum(a<v for a in vals)+sum(a==v for a in vals)-1 for v in vals]:raise ValueError("midrank certificate mismatch")
    obs=[{"row":i+1,"rank_first":str(F(a,2)),"rank_second":str(F(b,2)),"rank_difference":str(F(b-a,2))} for i,(a,b) in enumerate(zip(rx,ry))]
    kinds={"concordant":0,"discordant":0,"first_only_tie":0,"second_only_tie":0,"both_tied":0}
    detail=[]
    for i,j in itertools.combinations(range(n),2):
        a,b=sign(x[j]-x[i]),sign(y[j]-y[i])
        k="both_tied" if a==b==0 else "first_only_tie" if a==0 else "second_only_tie" if b==0 else "concordant" if a==b else "discordant"
        kinds[k]+=1;detail.append({"first_row":i+1,"second_row":j+1,"relation":k})
    if sum(kinds.values())!=n*(n-1)//2:raise ValueError("pair classification inconsistency")
    c,d,t,u=(kinds[k] for k in ("concordant","discordant","first_only_tie","second_only_tie"))
    denominator=(c+d+t)*(c+d+u);numerator=c-d
    if denominator:
        with localcontext() as ctx:
            ctx.prec=25; tau=str(Decimal(numerator)/Decimal(denominator).sqrt())
        kendall={"status":"defined","tau_b_decimal":tau,"tau_squared_exact":str(F(numerator*numerator,denominator)),"numerator":numerator,"denominator_squared":denominator}
        spearman={"status":"defined","native":result({"pairs":pairs})}
    else:
        kendall={"status":"undefined_constant_ranking","tau_b_decimal":None,"tau_squared_exact":None,"numerator":numerator,"denominator_squared":denominator}
        spearman={"status":"undefined_constant_ranking","native":None}
    return {"observations":obs,"ties":{"first":xt,"second":yt},"pair_counts":kinds,"pair_relations":detail,"spearman":spearman,"kendall":kendall}
def analyze(doc):
    if type(doc)is not dict or set(doc)!={"cases"} or type(doc["cases"])is not list or not 1<=len(doc["cases"])<=8:raise ValueError("1–8 cases required")
    seen=set();out=[]
    for c in doc["cases"]:
        if type(c)is not dict or set(c)!={"id","pairs"} or type(c["id"])is not str or not re.fullmatch(r"[a-z][a-z0-9_-]{0,47}",c["id"]) or c["id"] in seen:raise ValueError("invalid case")
        seen.add(c["id"]);out.append({"id":c["id"],**agreement(c["pairs"])})
    return out
def csvs(o):
    ranks_csv=io.StringIO(newline="");pairs_csv=io.StringIO(newline="")
    a=csv.writer(ranks_csv,lineterminator="\n");b=csv.writer(pairs_csv,lineterminator="\n")
    a.writerow(["case","row","first_midrank","second_midrank","second_minus_first"])
    b.writerow(["case","first_row","second_row","relation"])
    for c in o["cases"]:
        for r in c["observations"]:a.writerow([c["id"],r["row"],r["rank_first"],r["rank_second"],r["rank_difference"]])
        for r in c["pair_relations"]:b.writerow([c["id"],r["first_row"],r["second_row"],r["relation"]])
    return {"ranks.csv":ranks_csv.getvalue().encode(),"pairs.csv":pairs_csv.getvalue().encode()}
def render(o):
    e=lambda s:html.escape(str(s),quote=True)
    b=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>RankAudit Concordance Workshop</title><style>body{font:16px system-ui;max-width:850px;margin:auto;padding:1rem;color:#143b53}table{border-collapse:collapse;width:100%}th,td{padding:.4rem;border:1px solid #abc;text-align:left}section{break-inside:avoid}svg{width:100%;max-height:260px;display:block}</style><h1>RankAudit Concordance Workshop</h1><p>Compare paired abstract observations by rank, without displaying original values. Lines compare ranks of the same ordinal row. Neither agreement measure implies cause or statistical significance.</p>']
    for c in o["cases"]:
        b.append("<section><h2>"+e(c["id"])+"</h2>")
        n=len(c["observations"]);b.append('<svg role="img" aria-label="Each line joins its first and second midrank" viewBox="0 0 320 260"><text x="32" y="20">First rank</text><text x="219" y="20">Second rank</text>')
        for r in c["observations"]:
            y1=35+float((F(r["rank_first"])-1)*F(200,n-1));y2=35+float((F(r["rank_second"])-1)*F(200,n-1))
            b.append(f'<line x1="70" y1="{y1:.4f}" x2="250" y2="{y2:.4f}" stroke="#376e93" stroke-width="1.5"/><circle cx="70" cy="{y1:.4f}" r="3" fill="#18374a"/><circle cx="250" cy="{y2:.4f}" r="3" fill="#18374a"/>')
        b.append("</svg><p>Spearman: "+e(c["spearman"]["native"]["spearman_rho"] if c["spearman"]["native"] else "undefined (constant ranking)")+" · Kendall tau-b: "+e(c["kendall"]["tau_b_decimal"] if c["kendall"]["tau_b_decimal"] is not None else "undefined (constant ranking)")+"</p><p>Pair counts: "+e(", ".join(k.replace("_"," ")+": "+str(v) for k,v in c["pair_counts"].items()))+"</p><table><thead><tr><th>Observation row</th><th>First midrank</th><th>Second midrank</th><th>Difference</th></tr></thead><tbody>")
        for r in c["observations"]:b.append("<tr>"+"".join("<td>"+e(r[k])+"</td>" for k in ("row","rank_first","rank_second","rank_difference"))+"</tr>")
        b.append("</tbody></table></section>")
    b.append("<p>Source SHA-256: "+e(o["source_sha256"])+"</p><p>"+e(CREDIT)+"</p></html>")
    return "".join(b).encode()
def main():
    p=argparse.ArgumentParser(description=__doc__);q=p.add_subparsers(dest="action",required=True)
    for action in ("study","verify"):
        z=q.add_parser(action);z.add_argument("lesson",type=Path);z.add_argument("folder",type=Path)
    a=p.parse_args()
    try:
        raw,doc=read(a.lesson);record={"schema":"athos.rank-audit.workshop.v1","source_sha256":hashlib.sha256(raw).hexdigest(),"cases":analyze(doc)}
        files={"study.json":enc(record),"report.html":render(record),**csvs(record)}
        if a.action=="study":
            a.folder.mkdir()
            for n,b in files.items():
                with (a.folder/n).open("xb") as f:f.write(b)
        else:
            if any((a.folder/n).read_bytes()!=b for n,b in files.items()):raise ValueError("saved study differs")
        print(json.dumps({"action":a.action,"cases":len(record["cases"]),"undefined":sum(c["spearman"]["native"] is None for c in record["cases"]),"source_sha256":record["source_sha256"]},sort_keys=True))
    except (OSError,ValueError,TypeError,KeyError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
