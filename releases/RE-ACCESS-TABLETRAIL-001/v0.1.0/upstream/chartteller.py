"""ChartTeller: convert a dated table into an auditable chart description."""
import argparse,csv
from datetime import date
from decimal import Decimal,localcontext
from html import escape
import io,json,re,sys
from pathlib import Path

LIMIT=1_000_000
ROWS=2500
COUNT=16
DATE=re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
NUM=re.compile(r"[+-]?(?:[0-9]{1,13}(?:\.[0-9]{1,14})?|\.[0-9]{1,14})")
LABEL=re.compile(r"[^\x00-\x1f\x7f]{1,100}")
def field_text(x,key):
    if not isinstance(x,str) or x!=x.strip() or not LABEL.fullmatch(x) or not x.isprintable():
        raise ValueError(f"{key}: expected nonempty printable text of at most 100 characters")
    return x

def load(path):
    with path.open("rb") as f: raw=f.read(LIMIT+1)
    if len(raw)>LIMIT:raise ValueError(f"{path.name} exceeds 1 MB")
    return raw.decode("utf-8-sig")

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError(f"duplicate metadata field {k!r}")
        out[k]=v
    return out

def dataset(raw,meta):
    required={"title","units"}
    if not isinstance(meta,dict) or not required<=set(meta)<=required|{"expected_step_days","chart_type"}:
        raise ValueError("metadata requires title and units; optional expected_step_days and chart_type")
    title=field_text(meta["title"],"title")
    kind=meta.get("chart_type")
    if "chart_type" in meta and kind not in ("line","bar","area","scatter"):
        raise ValueError("chart_type must be line, bar, area or scatter")
    cadence=meta.get("expected_step_days")
    if "expected_step_days" in meta and (type(cadence) is not int or not 1<=cadence<=366):
        raise ValueError("expected_step_days must be an integer from 1 to 366")
    reader=csv.reader(io.StringIO(raw,newline=""),strict=True)
    header=next(reader,[])
    if not 2<=len(header)<=COUNT+1 or header[0]!="date":
        raise ValueError(f"CSV header must start with date and contain 1–{COUNT} series")
    names=[field_text(n,"series name") for n in header[1:]]
    keys=[x.casefold() for x in header]
    if len(set(keys))!=len(keys):raise ValueError("duplicate series name")
    units=meta["units"]
    if not isinstance(units,dict) or set(units)!=set(names):
        raise ValueError("units must name every CSV series and no others")
    units={n:field_text(units[n],f"unit for {n}") for n in names}
    dates=[];data={n:[] for n in names}
    for row in reader:
        nline=reader.line_num
        if len(dates)>=ROWS:raise ValueError(f"limit of {ROWS} rows exceeded")
        if len(row)!=len(header):raise ValueError(f"CSV line {nline}: row width does not match the header")
        ts=row[0]
        if not DATE.fullmatch(ts):raise ValueError(f"CSV line {nline}: use dates in YYYY-MM-DD")
        d=date.fromisoformat(ts)
        if dates and d<=dates[-1]:raise ValueError(f"CSV line {nline}: dates must be unique and increasing")
        dates.append(d)
        for n,x in zip(names,row[1:],strict=True):
            x=x.strip()
            if not x:
                data[n].append(None)
                continue
            if not NUM.fullmatch(x):raise ValueError(f"CSV line {nline}: invalid decimal in {n}")
            value=Decimal(x)
            if abs(value)>Decimal("1000000000000"):
                raise ValueError(f"CSV line {nline}: decimal magnitude exceeds 10^12 in {n}")
            data[n].append(value)
    if not dates:raise ValueError("CSV must include at least one data row")
    return title,units,cadence,dates,data,kind

def dec(x):
    if x==0:return "0"
    s=format(x,"f")
    return s.rstrip("0").rstrip(".") if "." in s else s

def packet(title,units,cadence,dates,data,kind):
    fields=[]
    gaps=[]
    if cadence:
        for left,right in zip(dates,dates[1:]):
            spacing=(right-left).days
            if spacing!=cadence:gaps.append({"from":str(left),"to":str(right),"elapsed_days":spacing,
                "omitted_grid_dates":(spacing//cadence-1 if spacing>cadence and spacing%cadence==0 else None)})
    for name,series in data.items():
        known=[(d,v) for d,v in zip(dates,series,strict=True) if v is not None]
        entry={"series":name,"unit":units[name],"observed":len(known),"missing_cells":len(dates)-len(known)}
        if known:
            first,last=known[0],known[-1]
            smallest=min(v for _,v in known);largest=max(v for _,v in known)
            def extrema(value):return {"value":dec(value),"dates":[str(d) for d,v in known if v==value]}
            entry.update(first={"date":str(first[0]),"value":dec(first[1])},
                         last={"date":str(last[0]),"value":dec(last[1])},minimum=extrema(smallest),maximum=extrema(largest))
            if len(known)>1:
                diff=last[1]-first[1]
                entry["endpoint_change"]={"delta":dec(diff),"direction":"up" if diff>0 else "down" if diff<0 else "unchanged"}
            recent=[]
            for a,b,va,vb in zip(dates,dates[1:],series,series[1:]):
                if va is not None and vb is not None and (cadence is None or (b-a).days==cadence):
                    recent.append((vb-va,a,b))
            if recent:
                delta,a,b=max(recent,key=lambda x:abs(x[0]))
                entry["largest_observed_adjacent_change"]={"delta":dec(delta),"from":str(a),"to":str(b)}
        fields.append(entry)
    return {"schema":"chartteller.description.v1","title":title,"period":[str(dates[0]),str(dates[-1])],
            "date_rows":len(dates),"chart_type":kind,"expected_step_days":cadence,"cadence_breaks":gaps,
            "series":fields,"data":[{"date":str(d),**{n:(None if vs[i] is None else dec(vs[i])) for n,vs in data.items()}}
                                  for i,d in enumerate(dates)]}

def summary(report):
    title=report["title"]
    start,end=report["period"]
    count=report["date_rows"]
    span=f"dated {start}" if start==end else f"from {start} to {end}"
    series_count=len(report["series"])
    kind=report["chart_type"]
    lead=f"{kind.capitalize()} chart: {title}" if kind else title
    rows="row" if count==1 else "rows"
    short=f"{lead}. {series_count} series, {count} dated {rows} {span}."
    detail=[]
    def dated(value):
        dates=value["dates"]
        head=", ".join(dates[:4])
        return head if len(dates)<=4 else f"{head}, and {len(dates)-4} other dates"
    for r in report["series"]:
        k=r["series"];u=r["unit"]
        if not r["observed"]:
            detail.append(f"{k}: no observed values; all {count} cells missing.")
            continue
        first,last=r["first"],r["last"]
        lower,upper=r["minimum"],r["maximum"]
        line=f"{k}: {r['observed']} observed; {r['missing_cells']} missing. "
        if "endpoint_change" in r:
            line+=(f"First {first['value']} {u} on {first['date']}; last {last['value']} {u} on {last['date']}. "
                   f"Endpoint change {r['endpoint_change']['delta']} {u}. ")
        line+=(f"Minimum {lower['value']} {u} on {dated(lower)}; maximum {upper['value']} {u} on {dated(upper)}.")
        if "largest_observed_adjacent_change" in r:
            jump=r["largest_observed_adjacent_change"]
            line+=f" Largest adjacent change {jump['delta']} {u}, from {jump['from']} to {jump['to']}."
        detail.append(line)
    if report["cadence_breaks"]:
        n=len(report["cadence_breaks"])
        suffix="interval differs" if n==1 else "intervals differ"
        detail.append(f"{n} {suffix} from the expected {report['expected_step_days']}-day step; inspect exact intervals in the data.")
    return short,detail

def render_html(report):
    title=escape(report["title"])
    short,details=summary(report)
    names=[r["series"] for r in report["series"]]
    headings="".join(f'<th scope="col">{escape(r["series"])} ({escape(r["unit"])})</th>' for r in report["series"])
    body=[]
    for row in report["data"]:
        fields="".join(f'<td>{escape(row[n]) if row[n] is not None else "Missing"}</td>' for n in names)
        body.append(f'<tr><th scope="row">{row["date"]}</th>{fields}</tr>')
    gaplist=""
    if report["cadence_breaks"]:
        gaplist='<h2>Intervals that differ from the expected step</h2><ul>'+''.join(
            f'<li>{a["from"]} to {a["to"]}: {a["elapsed_days"]} days.</li>' for a in report["cadence_breaks"])+'</ul>'
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title></head>'
            f'<body><main><h1>{title}</h1><p>{escape(short)}</p><h2>Long description</h2>'
            +''.join("<p>"+escape(w)+"</p>" for w in details)+gaplist+
            f'<h2>Exact data</h2><table><caption>{title}: observations by date</caption><thead><tr>'
            f'<th scope="col">Date</th>{headings}</tr></thead><tbody>\n'+"\n".join(body)+
            '\n</tbody></table></main></body></html>\n')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv",type=Path);p.add_argument("meta",type=Path)
    p.add_argument("--format",choices=("json","text","html"),default="text")
    a=p.parse_args()
    try:
        with localcontext() as c:
            c.prec=45
            r=packet(*dataset(load(a.csv),json.loads(load(a.meta),object_pairs_hook=unique)))
        if a.format=="json":print(json.dumps(r,indent=2,ensure_ascii=False))
        elif a.format=="html":print(render_html(r),end="")
        else:
            short,description=summary(r)
            print(short+"\n\n"+"\n".join(description))
    except (OSError,ValueError,csv.Error,RecursionError) as exc:
        p.exit(2,f"chartteller: {exc}\n")
    return 0

if __name__=="__main__":sys.exit(main())

