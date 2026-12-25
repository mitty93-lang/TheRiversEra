"""Retrospective national domestic water use accounting, fixed published aggregate."""
import argparse,hashlib,io,json,sys,zipfile,csv
from fractions import Fraction as F
from types import SimpleNamespace
from itertools import product
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
DATA_PIN="456dd423474ec129a325b414c391091ad3939eba228fc3acb35ef6598be86157"
FRAGMENT_PIN="72096721ca62ea4d8e7dc7883139c12ac4b05034deda8cc5ca5b44441b840ea7"
LIMIT=8*1024*1024
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,indent=2,allow_nan=False)+"\n").encode()
def need(x,m):
    if not x:raise ValueError(m)
def read(p,n):
    p=Path(p);need(not p.is_symlink()and p.is_file(),"regular local file required")
    with p.open("rb")as f:b=f.read(n+1)
    need(len(b)<=n,"file too large");return b
def source():
    b=read(Path(__file__).resolve().parent/"upstream"/"product-fragment.txt",80)
    need(sha(b)==FRAGMENT_PIN and b in Path(__file__).read_bytes(),"native product expression mismatch")
def agg(population_million,rate):
    c=SimpleNamespace(per_crew=rate,crew=population_million)
    demand = c.per_crew * c.crew
    return demand/1000  # billion US gal/day from million people and gal/person/day
def interval(a,step):
    return a-step/2,a+step/2
def fields(x,s):need(type(x)is dict and set(x)==set(s.split()),"unexpected fields")
def pairs(xs):
    d={}
    for k,v in xs:
        need(k not in d,"duplicate field");d[k]=v
    return d
def parse(raw):
    need(sha(raw)==DATA_PIN,"only exact pinned historical transcription supported")
    x=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs);need(x["schema"]=="rivers.domesticwater.usgs-cir1441.v1","source schema")
    return x
def components(p0,q0,p1,q1):
    r0=q0*1000/p0;r1=q1*1000/p1
    p_first=agg(p1,r0)-q0; r_second=q1-agg(p1,r0)
    r_first=agg(p0,r1)-q0; p_second=q1-agg(p0,r1)
    pop=(p_first+p_second)/2; rate=(r_first+r_second)/2
    need(pop+rate==q1-q0,"decomposition inconsistency")
    return dict(rate0=r0,rate1=r1,pop_first=p_first,rate_second=r_second,rate_first=r_first,pop_second=p_second,population_component=pop,rate_component=rate,total_change=q1-q0,counterfactual_pop2015_rate2010=agg(p1,r0),counterfactual_pop2010_rate2015=agg(p0,r1))
def numerical(v):
    if isinstance(v,F):return str(v)
    if type(v)is dict:return {k:numerical(x)for k,x in v.items()}
    if type(v)is list:return [numerical(x)for x in v]
    if type(v)is tuple:return [numerical(x)for x in v]
    return v
def study(raw):
    source();x=parse(raw);a,b=x["observations"];ps=F(x["population_printed_step_million"]);qs=F(x["domestic_printed_step_billion_us_gallons_per_day"]);rs=F(x["rate_printed_step_gpcd"])
    p0,p1=[F(z["population_million"])for z in(a,b)];q0,q1=[F(z["domestic_billion_us_gallons_per_day"])for z in(a,b)]
    z=components(p0,q0,p1,q1);L=F(231)*F("2.54")**3/1000
    rows=[]
    for ob,p,q in ((a,p0,q0),(b,p1,q1)):
        pl,ph=interval(p,ps);ql,qh=interval(q,qs);r=1000*q/p;rl,rh=1000*ql/ph,1000*qh/pl;reported=F(ob["published_us_gallons_per_capita_day"]);lo,hi=interval(reported,rs)
        rows.append(dict(year=ob["year"],population_million=p,total_billion_us_gal_day=q,published_gpcd=reported,implied_gpcd=r,implied_liters_per_person_day=r*L,rounding_population_interval=[pl,ph],rounding_total_interval=[ql,qh],rounding_implied_rate_interval=[rl,rh],reported_rate_rounding_interval=[lo,hi],reported_interval_intersects_implied=not(rh<lo or hi<rl)))
    corners=[components(p,q,P,Q)for p,q,P,Q in product(interval(p0,ps),interval(q0,qs),interval(p1,ps),interval(q1,qs))]
    corner_ranges={k:[min(w[k]for w in corners),max(w[k]for w in corners)]for k in ("population_component","rate_component","total_change")}
    dlo,dhi=interval(q1,qs)[0]-interval(q0,qs)[1],interval(q1,qs)[1]-interval(q0,qs)[0]
    rlo,rhi=rows[1]["rounding_implied_rate_interval"][0]-rows[0]["rounding_implied_rate_interval"][1],rows[1]["rounding_implied_rate_interval"][1]-rows[0]["rounding_implied_rate_interval"][0]
    return numerical(dict(schema="rivers.domesticwater.ledger.v1",credit=CREDIT,source_sha256=sha(raw),source=x["sources"],rows=rows,liters_per_us_gallon=L,arithmetic_decomposition_billion_gal_day={k:v for k,v in z.items()if k not in ('rate0','rate1')},total_change_pct=(q1-q0)/q0*100,implied_rate_change_pct=(z["rate1"]-z["rate0"])/z["rate0"]*100,rounding_total_change_interval=[dlo,dhi],rounding_rate_change_interval=[rlo,rhi],decline_robust_to_printed_rounding=dhi<0 and rhi<0,corner_count=len(corners),corner_component_observed_ranges=corner_ranges,corner_scope="endpoint combinations only, not statistical uncertainty or global bounds",scope="Historical national residential aggregate accounting, not current forecast, individual requirement, causal attribution or physical design."))
def bundle(raw):
    r=study(raw);t=io.StringIO(newline="");w=csv.writer(t,lineterminator="\n");w.writerow(["year","population_million","total_billion_us_gal_day","published_gpcd","implied_gpcd_exact","implied_liters_per_person_day_exact"])
    for z in r["rows"]:w.writerow([z[k]for k in ("year","population_million","total_billion_us_gal_day","published_gpcd","implied_gpcd","implied_liters_per_person_day")])
    files={"USGS-NATIONAL-2010-2015.json":raw,"report.json":enc(r),"summary.csv":t.getvalue().encode()}
    files["SHA256SUMS"]="".join(sha(v)+"  "+k+"\n"for k,v in sorted(files.items())).encode()
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w")as z:
        for k,v in sorted(files.items()):
            i=zipfile.ZipInfo(k,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    b=out.getvalue();need(len(b)<=LIMIT,"packet bound");return b
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("mode",choices=("report","export","verify"));p.add_argument("source");p.add_argument("archive",nargs="?",type=Path);q=p.parse_args()
    try:
        raw=read(q.source,65536)
        if q.mode=="report":
            need(q.archive is None,"report takes no archive");print(enc(study(raw)).decode(),end="");return 0
        need(q.archive is not None,"archive required");b=bundle(raw)
        if q.mode=="export":
            need(q.archive.suffix.lower()==".zip","ZIP required")
            with q.archive.open("xb")as f:f.write(b)
        else:need(read(q.archive,LIMIT)==b,"exact archive replay mismatch")
        print(sha(b));return 0
    except(ValueError,TypeError,KeyError,OSError,ArithmeticError,RecursionError)as e:print("DomesticWater:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
