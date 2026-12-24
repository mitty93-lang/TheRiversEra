"""Offline graph-paper lesson, submission, and feedback studio."""
import argparse,csv,hashlib,html,json,re,sqlite3,sys
from contextlib import closing
from pathlib import Path
from fractions import Fraction as F
from gridsurvey import survey
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def ident(s):
    if type(s)is not str or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}",s):raise ValueError("invalid pseudonymous identifier")
    return s
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate JSON field")
        d[k]=v
    return d
def load(p):
    with Path(p).open("rb") as f:b=f.read(1000001)
    if len(b)>1000000:raise ValueError("input limit")
    return json.loads(b,object_pairs_hook=unique)
def wire(d):return json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=True)
def write(p,b):
    with Path(p).open("xb") as f:f.write(b)
def open_db(p,create=False):
    p=Path(p)
    if create:
        with p.open("xb"):pass
    elif p.is_symlink() or not p.is_file():raise ValueError("database missing")
    c=sqlite3.connect(p)
    c.execute("PRAGMA foreign_keys=ON")
    if create:
        c.executescript("CREATE TABLE exercises (name TEXT PRIMARY KEY, spec TEXT NOT NULL); CREATE TABLE attempts (exercise TEXT REFERENCES exercises(name), alias TEXT, attempt INTEGER, response TEXT, report TEXT, PRIMARY KEY(exercise,alias,attempt));")
    return c
def exercise(c,name,spec):
    ident(name)
    if type(spec)is not dict or set(spec)!={"unit","unit_per_grid_step","allowed_area_error","outlines"}:raise ValueError("invalid exercise")
    if type(spec["outlines"])is not list or not 1<=len(spec["outlines"])<=20:raise ValueError("one to 20 classroom outlines")
    # Teacher input lacks answers; native engine validates geometry and common units.
    rows=[]
    for q in spec["outlines"]:
        if type(q)is not dict or set(q)!={"id","vertices","integer_grid_audit"}:raise ValueError("expected outline without recorded_area")
        ident(q["id"])
        # Bound diagram extent for a legible printable figure.
        if any(abs(F(x))>100 for row in q["vertices"] for x in row):raise ValueError("diagram coordinate bound")
        rows.append(dict(q,recorded_area="0"))
    survey(wire(dict(spec,outlines=rows)).encode())
    c.execute("INSERT INTO exercises VALUES(?,?)",(name,wire(spec)))
def get(c,name):
    r=c.execute("SELECT spec FROM exercises WHERE name=?",(ident(name),)).fetchone()
    if r is None:raise ValueError("unknown exercise")
    return json.loads(r[0])
def submit(c,name,alias,answers):
    ident(alias); spec=get(c,name)
    if type(answers)is not dict or set(answers)!={q["id"] for q in spec["outlines"]}:raise ValueError("submit exactly one area per outline")
    raw=wire(dict(spec,outlines=[dict(q,recorded_area=answers[q["id"]]) for q in spec["outlines"]])).encode()
    result=survey(raw)
    c.execute("BEGIN IMMEDIATE")
    n=c.execute("SELECT COALESCE(MAX(attempt),0)+1 FROM attempts WHERE exercise=? AND alias=?",(name,alias)).fetchone()[0]
    c.execute("INSERT INTO attempts VALUES(?,?,?,?,?)",(name,alias,n,wire(answers),wire(result)))
    return {"exercise":name,"alias":alias,"attempt":n,"report":result}
def attempt(c,name,alias,n):
    r=c.execute("SELECT report FROM attempts WHERE exercise=? AND alias=? AND attempt=?",(ident(name),ident(alias),n)).fetchone()
    if r is None:raise ValueError("unknown attempt")
    return json.loads(r[0])
def page(title,body):
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+'</title><style>body{font:17px system-ui;max-width:900px;margin:auto;padding:1rem;color:#172238}h1,h2{color:#184b75}section{border:1px solid #b0bcc8;padding:1rem;margin:1rem 0;break-inside:avoid}svg{display:block;width:100%;height:230px;background:#fff}table{border-collapse:collapse;width:100%}td,th{border:1px solid #c8d1db;padding:.5rem;text-align:left}@media print{body{padding:0}section{break-inside:avoid}}</style><h1>'+html.escape(title)+'</h1>'+body+'<p>'+html.escape(CREDIT)+'</p></html>').encode()
def diagram(vertices):
    ps=[(F(x),F(y)) for x,y in vertices]
    lo=min(x for x,y in ps); hi=max(x for x,y in ps); bot=min(y for x,y in ps); top=max(y for x,y in ps)
    scale=F(180,max(hi-lo,top-bot))
    def xy(x,y):return (float(25+(x-lo)*scale),float(25+(top-y)*scale))
    points=" ".join(f"{a:.3f},{b:.3f}" for a,b in (xy(x,y) for x,y in ps))
    # Graph coordinate labels are exact; diagram is schematic, no physical scale.
    labels=[]
    for x,y in ps:
        a,b=xy(x,y);labels.append(f'<text x="{a:.3f}" y="{b-5:.3f}" font-size="9">({html.escape(str(x))},{html.escape(str(y))})</text>')
    return '<svg viewBox="0 0 260 230" role="img" aria-label="Schematic polygon with labeled grid vertices"><polygon fill="#d8eaf5" stroke="#184b75" stroke-width="1" points="'+points+'"/>'+''.join(labels)+'</svg>'
def handout(spec,name):
    body='<p>Compute each outlined area from the exact graph coordinates, using '+html.escape(str(spec["unit_per_grid_step"]))+' '+html.escape(spec["unit"])+' per grid step. Diagrams are schematic, not physical rulers.</p>'
    for q in spec["outlines"]:
        body+="<section><h2>"+html.escape(q["id"])+"</h2>"+diagram(q["vertices"])+"<p>Recorded area: __________________</p><p>Show your work: ___________________________</p></section>"
    return page("GridSurvey lesson "+name,body)
def feedback(name,alias,n,r):
    body=f"<p>Alias {html.escape(alias)} · attempt {n} · flagged outlines {r['review_count']}.</p><p>Units: {html.escape(r['area_unit'])}</p>"
    for q in r["outlines"]:
        body+="<section><h2>"+html.escape(q["id"])+"</h2><p>Recorded: "+html.escape(q["recorded_area"])+"; exact reference: "+html.escape(q["computed_area"])+"; signed difference: "+html.escape(q["signed_area_difference"])+"</p><p>"+html.escape("; ".join(q["issues"]) or "Within declared checks")+"</p><p>Scaled centroid: "+html.escape(", ".join(q["scaled_centroid"]))+"</p></section>"
    return page("Feedback: "+name,body)
def cohort(c,name):
    get(c,name);rows=c.execute("SELECT alias,attempt,report FROM attempts WHERE exercise=? ORDER BY alias,attempt",(name,)).fetchall();out=[]
    for alias,n,r in rows:
        d=json.loads(r);out.append({"alias":alias,"attempt":n,"outlines":len(d["outlines"]),"flagged":d["review_count"]})
    return out
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("db",type=Path)
    q=p.add_subparsers(dest="action",required=True);q.add_parser("init")
    for k in ("exercise","handout","submit","feedback","cohort"):
        s=q.add_parser(k);s.add_argument("name")
        if k in ("submit","feedback"):s.add_argument("alias")
        if k in ("exercise","submit","handout","feedback","cohort"):s.add_argument("file",type=Path)
        if k=="feedback":s.add_argument("attempt",type=int)
    a=p.parse_args()
    try:
        with closing(open_db(a.db,a.action=="init")) as c:
            with c:
                if a.action=="init":result={"created":True}
                elif a.action=="exercise":exercise(c,a.name,load(a.file));result={"exercise":a.name}
                elif a.action=="handout":write(a.file,handout(get(c,a.name),a.name));result={"exported":a.file.name}
                elif a.action=="submit":result=submit(c,a.name,a.alias,load(a.file))
                elif a.action=="feedback":write(a.file,feedback(a.name,a.alias,a.attempt,attempt(c,a.name,a.alias,a.attempt)));result={"exported":a.file.name}
                elif a.action=="cohort":
                    rows=cohort(c,a.name)
                    with a.file.open("x",encoding="utf-8",newline="") as f:
                        w=csv.DictWriter(f,fieldnames=["alias","attempt","outlines","flagged"]);w.writeheader();w.writerows(rows)
                    result={"rows":len(rows)}
        print(json.dumps(result,sort_keys=True,indent=2))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OSError,sqlite3.Error,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
