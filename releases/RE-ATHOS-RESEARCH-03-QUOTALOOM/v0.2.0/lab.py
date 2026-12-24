"""Classroom integer apportionment: exact quota, ties and consecutive-total comparisons."""
import argparse,csv,hashlib,html,io,json,math,re
from fractions import Fraction as F
from pathlib import Path
from quota import apportion,pairs
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def enc(o):return (json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def read(p):
    with p.open("rb") as f:b=f.read(65537)
    if len(b)>65536:raise ValueError("lesson exceeds 64 KiB")
    return b,json.loads(b,object_pairs_hook=pairs)
def total(n,w):
    native=apportion({"units":n,"weights":w})
    rows=native["rows"];remainders={r["id"]:F(r["quota_exact"])-r["floor"] for r in rows}
    seats=sum(r["extra"] for r in rows);order=sorted(remainders,key=lambda k:(-remainders[k],k))
    if native["remainder_award_order"]!=order[:seats] or sum(r["units"] for r in rows)!=n:raise ValueError("native quota consistency")
    cutoff=remainders[order[seats-1]] if seats else None
    tied=[k for k in order if cutoff is not None and remainders[k]==cutoff]
    fixed=[k for k in order if cutoff is not None and remainders[k]>cutoff]
    choose=seats-len(fixed)
    # Error of any floor/ceil allocation equals the sum of unawarded fractional parts
    # plus one minus each awarded fractional part. Highest residuals minimize it.
    error=sum((abs(F(r["quota_exact"])-r["units"]) for r in rows),F(0))
    check=sum(remainders.values(),F(0))+seats-2*sum((remainders[k] for k in order[:seats]),F(0))
    if error!=check:raise ValueError("exact error certificate mismatch")
    return {"native":native,"remainders":{k:str(v) for k,v in remainders.items()},"absolute_error":str(error),"cutoff":str(cutoff) if cutoff is not None else None,"mandatory_awards":fixed,"cutoff_tied_ids":tied,"awards_among_tied":choose,"optimal_tie_choices":math.comb(len(tied),choose)}
def analyze(doc):
    if type(doc)is not dict or set(doc)!={"scenarios"} or type(doc["scenarios"])is not list or not 1<=len(doc["scenarios"])<=8:raise ValueError("expected 1–8 scenarios")
    seen=set();allresults=[]
    for c in doc["scenarios"]:
        if type(c)is not dict or set(c)!={"id","weights","start","stop"} or type(c["id"])is not str or not re.fullmatch(r"[a-z][a-z0-9_-]{0,47}",c["id"]) or c["id"] in seen:raise ValueError("invalid scenario")
        w=c["weights"];lo=c["start"];hi=c["stop"]
        if type(w)is not dict or not 1<=len(w)<=16 or any(type(v)is not int or not 0<=v<=1000 for v in w.values()) or type(lo)is not int or type(hi)is not int or not 0<=lo<=hi<=300 or hi-lo>100:raise ValueError("classroom bounds")
        seen.add(c["id"]);results=[total(n,w) for n in range(lo,hi+1)]
        transitions=[]
        for a,b in zip(results,results[1:]):
            x={r["id"]:r["units"] for r in a["native"]["rows"]};y={r["id"]:r["units"] for r in b["native"]["rows"]}
            delta={k:y[k]-x[k] for k in x}
            if sum(delta.values())!=1:raise ValueError("transition conservation")
            transitions.append({"from":a["native"]["units"],"to":b["native"]["units"],"delta":delta,"decreases":[k for k,v in delta.items() if v<0]})
        allresults.append({"scenario":c,"totals":results,"transitions":transitions,"decrease_transition_count":sum(bool(x["decreases"]) for x in transitions)})
    return allresults
def make_csv(record):
    b=io.StringIO(newline="");w=csv.writer(b,lineterminator="\n")
    w.writerow(["scenario","total","category","weight","exact_quota","floor","extra","units","previous_total_change","absolute_error","optimal_tie_choices"])
    for s in record["scenarios"]:
        for i,r in enumerate(s["totals"]):
            for row in r["native"]["rows"]:
                delta="" if i==0 else s["transitions"][i-1]["delta"][row["id"]]
                w.writerow([s["scenario"]["id"],r["native"]["units"],row["id"],row["weight"],row["quota_exact"],row["floor"],row["extra"],row["units"],delta,r["absolute_error"],r["optimal_tie_choices"]])
    return b.getvalue().encode()
def render(record):
    e=lambda x:html.escape(str(x),quote=True)
    out=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>QuotaLoom Lab</title><style>body{font:16px system-ui;max-width:1000px;margin:auto;padding:1rem;color:#18374a}table{border-collapse:collapse;width:100%;margin-bottom:1rem}th,td{padding:.45rem;border:1px solid #9fb3c5;text-align:left}.loss{background:#ffe6cb}section{break-inside:avoid}small{overflow-wrap:anywhere}</style><h1>QuotaLoom Classroom Lab</h1><p>Exact largest-remainder allocation of abstract counted tokens. Compare how the result changes when the total increases by one. Highlighted rows exhibit a decrease in at least one category. All ties use alphabetical IDs.</p>']
    for s in record["scenarios"]:
        out.append("<section><h2>"+e(s["scenario"]["id"])+"</h2><p>Decrease transitions: "+e(s["decrease_transition_count"])+"</p><table><thead><tr><th>Total</th>")
        keys=[r["id"] for r in s["totals"][0]["native"]["rows"]]
        out.extend("<th>"+e(k)+"</th>" for k in keys);out.append("<th>Absolute error</th><th>Optimal tie choices</th></tr></thead><tbody>")
        for i,r in enumerate(s["totals"]):
            loss=i>0 and s["transitions"][i-1]["decreases"]
            out.append(('<tr class="loss">' if loss else "<tr>")+"<td>"+e(r["native"]["units"])+"</td>")
            out.extend("<td>"+e(row["units"])+"</td>" for row in r["native"]["rows"])
            out.append("<td>"+e(r["absolute_error"])+"</td><td>"+e(r["optimal_tie_choices"])+"</td></tr>")
        out.append("</tbody></table><p>Decrease details:</p><ul>")
        for t in s["transitions"]:
            if t["decreases"]:out.append("<li>"+e(t["from"])+" to "+e(t["to"])+": "+e(", ".join(k+" "+str(t["delta"][k]) for k in t["decreases"]))+"</li>")
        out.append("</ul></section>")
    out.append("<p><small>Source SHA-256: "+e(record["source_sha256"])+"</small></p><p>"+e(CREDIT)+"</p></html>")
    return "".join(out).encode()
def main():
    p=argparse.ArgumentParser(description=__doc__);q=p.add_subparsers(dest="action",required=True)
    for action in ("study","verify"):
        a=q.add_parser(action);a.add_argument("lesson",type=Path);a.add_argument("folder",type=Path)
    a=p.parse_args()
    try:
        raw,lesson=read(a.lesson);result={"schema":"athos.quotaloom.lab.v1","source_sha256":hashlib.sha256(raw).hexdigest(),"scenarios":analyze(lesson)}
        files={"study.json":enc(result),"allocations.csv":make_csv(result),"report.html":render(result)}
        if a.action=="study":
            a.folder.mkdir()
            for n,b in files.items():
                with (a.folder/n).open("xb") as f:f.write(b)
        else:
            if any((a.folder/n).read_bytes()!=b for n,b in files.items()):raise ValueError("study output differs")
        print(json.dumps({"action":a.action,"scenarios":len(result["scenarios"]),"decrease_transitions":sum(s["decrease_transition_count"] for s in result["scenarios"]),"source_sha256":result["source_sha256"]},sort_keys=True))
    except (OSError,ValueError,TypeError,KeyError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
