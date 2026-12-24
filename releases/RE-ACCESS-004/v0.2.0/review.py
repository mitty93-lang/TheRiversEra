"""Local educational chart revision comparison, exact dated cells and explicit missing states."""
import argparse,csv,hashlib,html,io,json,sys,unicodedata,zipfile
from decimal import localcontext
from fractions import Fraction
from pathlib import Path
from legacy.chartteller import dataset,packet,summary,render_html,unique
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def sha(b):return hashlib.sha256(b).hexdigest()
def wire(x):return (json.dumps(x,ensure_ascii=True,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local input required")
    with p.open("rb") as f:b=f.read(131073)
    if len(b)>131072:raise ValueError("input exceeds 128 KiB")
    return b
def describe(raw,meta):
    with localcontext() as ctx:
        ctx.prec=45
        spec=dataset(raw.decode("utf-8-sig"),json.loads(meta.decode("utf-8-sig"),object_pairs_hook=unique))
        if len(spec[3])>500 or len(spec[4])>8:raise ValueError("workshop supports 500 dates and 8 series")
        r=packet(*spec)
    return r
def observations(report):
    return {row["date"]:{k:v for k,v in row.items() if k!="date"} for row in report["data"]}, {s["series"]:s["unit"] for s in report["series"]}
def cell(data,units,d,n):
    if n not in units:return {"state":"absent-series","value":None}
    if d not in data:return {"state":"absent-date","value":None}
    value=data[d][n]
    return {"state":"missing" if value is None else "observed","value":value}
def classify(a,b,unit_same):
    x,y=a["state"],b["state"]
    if x==y=="observed":
        if not unit_same:return "unit-changed",None
        change=Fraction(b["value"])-Fraction(a["value"])
        return ("unchanged" if not change else "value-changed"),str(change)
    if x==y:return "unchanged-state",None
    return x+"-to-"+y,None
def compare(inputs):
    a=describe(inputs["before.csv"],inputs["before-meta.json"]);b=describe(inputs["after.csv"],inputs["after-meta.json"])
    da,ua=observations(a);db,ub=observations(b)
    labels=sorted(set(ua)|set(ub));dates=sorted(set(da)|set(db));rows=[];counts={}
    # Case-only aliases explicitly remain separate labels, with a visible warning.
    aliases=[]
    for n in labels:
        for m in labels:
            if n<m and n.casefold()==m.casefold():aliases.append([n,m])
    for d in dates:
        for n in labels:
            old=cell(da,ua,d,n);new=cell(db,ub,d,n)
            # no synthetic coordinate when neither snapshot contains the series-date cell
            if old["state"].startswith("absent") and new["state"].startswith("absent"):continue
            status,delta=classify(old,new,n in ua and n in ub and ua[n]==ub[n]);counts[status]=counts.get(status,0)+1
            rows.append(dict(date=d,series=n,before=old,after=new,before_unit=ua.get(n),after_unit=ub.get(n),status=status,delta=delta))
    fields=["title","chart_type","expected_step_days"]
    result={"schema":"chartteller.revision-review.v1","credit":CREDIT,"input_sha256":{k:sha(v) for k,v in sorted(inputs.items())},"before":a,"after":b,"metadata_changes":{k:{"before":a[k],"after":b[k]} for k in fields if a[k]!=b[k]},"series_added":sorted(set(ub)-set(ua)),"series_removed":sorted(set(ua)-set(ub)),"units_changed":{n:{"before":ua[n],"after":ub[n]} for n in labels if n in ua and n in ub and ua[n]!=ub[n]},"case_aliases":aliases,"date_rows_added":sorted(set(db)-set(da)),"date_rows_removed":sorted(set(da)-set(db)),"status_counts":counts,"cells":rows}
    result["receipt_sha256"]=sha(wire(result));return result
def csv_label(x):
    return "\x27"+x if isinstance(x,str) and unicodedata.normalize("NFKC",x).startswith(("=","+","-","@")) else x
def display_cell(x):return x["value"] if x["state"]=="observed" else x["state"]
def export(inputs):
    r=compare(inputs);stream=io.StringIO(newline="");w=csv.writer(stream,lineterminator="\n");w.writerow(["date","series","before_state","before_value","before_unit","after_state","after_value","after_unit","status","delta"])
    table=[]
    for t in r["cells"]:
        fields=[t["date"],t["series"],t["before"]["state"],t["before"]["value"],t["before_unit"],t["after"]["state"],t["after"]["value"],t["after_unit"],t["status"],t["delta"]];w.writerow([csv_label(v) if i in (1,4,7) else v for i,v in enumerate(fields)])
        table.append("<tr><th scope=row>"+html.escape(t["date"]+" / "+t["series"])+"</th>"+"".join("<td>"+html.escape(str(v) if v is not None else "Unavailable")+"</td>" for v in [display_cell(t["before"]),t["before_unit"],display_cell(t["after"]),t["after_unit"],t["status"],t["delta"]])+"</tr>")
    h=("<!doctype html><html lang=en><meta charset=utf-8><title>Chart revision comparison</title><style>body{font:16px system-ui;margin:2rem}table{border-collapse:collapse}td,th{padding:.4rem;border:1px solid #777}</style><main><h1>Chart revision comparison</h1><p>Exact dated input cells only. No interpolation.</p><p>Metadata changes: "+html.escape(json.dumps(r["metadata_changes"],ensure_ascii=False))+"</p><p>Case-only aliases: "+html.escape(json.dumps(r["case_aliases"],ensure_ascii=False))+"</p><table><caption>Dated comparison of present cells</caption><thead><tr>"+"".join("<th scope=col>"+a+"</th>" for a in ["Date / series","Before","Before unit","After","After unit","Status","Exact delta"])+"</tr></thead><tbody>"+"".join(table)+"</tbody></table><p>"+CREDIT+"</p></main></html>").encode()
    files={**inputs,"review.json":wire(r),"cells.csv":stream.getvalue().encode(),"review.html":h,"before.html":render_html(r["before"]).encode(),"after.html":render_html(r["after"]).encode()}
    files["SHA256SUMS"]="".join(f"{sha(v)}  {k}\n" for k,v in sorted(files.items())).encode()
    z=io.BytesIO()
    with zipfile.ZipFile(z,"w") as f:
        for k,v in sorted(files.items()):
            i=zipfile.ZipInfo(k,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;f.writestr(i,v)
    return z.getvalue()
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("mode",choices=("report","export","verify"));p.add_argument("before_csv");p.add_argument("before_meta");p.add_argument("after_csv");p.add_argument("after_meta");p.add_argument("archive",nargs="?");a=p.parse_args()
    try:
        inputs={k:read(v) for k,v in zip(("before.csv","before-meta.json","after.csv","after-meta.json"),(a.before_csv,a.before_meta,a.after_csv,a.after_meta),strict=True)}
        if a.mode=="report":
            if a.archive:raise ValueError("report needs no archive")
            print(wire(compare(inputs)).decode(),end="");return
        if not a.archive:raise ValueError("archive required")
        expected=export(inputs);q=Path(a.archive)
        if a.mode=="export":
            with q.open("xb") as f:f.write(expected)
        elif q.is_symlink() or not q.is_file() or q.stat().st_size!=len(expected) or q.read_bytes()!=expected:raise ValueError("archive mismatch")
        print(wire({"archive_sha256":sha(expected),"mode":a.mode}).decode(),end="")
    except (ValueError,TypeError,KeyError,OverflowError,RecursionError,OSError,csv.Error):p.exit(2,"Chart review rejected: invalid data or archive mismatch\n")
if __name__=="__main__":main()
