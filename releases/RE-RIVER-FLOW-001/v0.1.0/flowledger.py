import argparse, csv, json, re, sys
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

META=('agency_cd','site_no','datetime')
AF=Decimal(43560)
DAY=Decimal(86400)

def report(path, site, start, end, rolling=7):
    if start>end or (end-start).days>3660 or not 1<=rolling<=366:
        raise ValueError("invalid date range or rolling window")
    values={}
    with path.open(encoding='utf-8', newline='') as file:
        reader=csv.reader((line for line in file if line.strip() and not line.startswith('#')), delimiter='\t')
        headers=next(reader,[])
        fields=[f for f in headers if re.fullmatch(r'\d+_00060_00003',f)]
        if len(fields)!=1 or len(set(headers))!=len(headers) or any(f not in headers for f in (*META,fields[0]+'_cd')):
            raise ValueError("expected one USGS daily mean discharge series with qualifiers")
        signature=next(reader,[])
        if len(signature)!=len(headers) or any(not re.fullmatch(r'\d+[snd]',x) for x in signature):
            raise ValueError("invalid RDB type row")
        for raw in reader:
            if len(raw)!=len(headers):
                raise ValueError("row width mismatch")
            row=dict(zip(headers,raw))
            if row['site_no']!=site or row['agency_cd']!='USGS':
                continue
            dt=date.fromisoformat(row['datetime'])
            if not start<=dt<=end:
                continue
            if dt in values:
                raise ValueError(f"duplicate date: {dt}")
            amount=row[fields[0]].strip()
            q=set(row[fields[0]+'_cd'].split(','))
            if 'A' not in q or 'P' in q:
                values[dt]=(None,'not-approved')
            elif not amount:
                values[dt]=(None,'blank')
            else:
                v=Decimal(amount)
                if not v.is_finite() or v<0:
                    raise ValueError(f"invalid flow on {dt}")
                values[dt]=(v,None)
    days=[start+timedelta(days=i) for i in range((end-start).days+1)]
    gaps=[{'date':str(d),'reason':values.get(d,(None,'missing'))[1]} for d in days if values.get(d,(None,'missing'))[0] is None]
    accepted=[(d,values[d][0]) for d in days if d in values and values[d][0] is not None]
    total=sum((v for _,v in accepted), Decimal(0))
    def f(x): return round(float(x),6)
    windows=[]
    run=[]
    for d in days:
        v=values.get(d,(None,None))[0]
        if v is None:
            run=[]
            continue
        run.append(v)
        if len(run)>rolling: run.pop(0)
        if len(run)==rolling: windows.append((d,sum(run)/rolling))
    peak=max(accepted,key=lambda dv:dv[1],default=None)
    low=min(windows,key=lambda dv:dv[1],default=None)
    return {'site':site,'start':str(start),'end':str(end),'expected_days':len(days),'approved_days':len(accepted),'gaps':gaps,
        'observed_volume_acre_ft':f(total*DAY/AF),'complete_interval_volume_acre_ft':None if gaps else f(total*DAY/AF),
        'approved_mean_cfs':f(total/len(accepted)) if accepted else None,
        'highest_daily_mean':None if peak is None else {'date':str(peak[0]),'cfs':f(peak[1])},
        'rolling_days':rolling,'eligible_rolling_windows':len(windows),
        'lowest_rolling_mean':None if low is None else {'end_date':str(low[0]),'cfs':f(low[1])}}

def main():
    ap=argparse.ArgumentParser(description="Audit approved USGS RDB daily mean flow, record coverage and summarize volume.")
    ap.add_argument('rdb',type=Path); ap.add_argument('site'); ap.add_argument('start',type=date.fromisoformat); ap.add_argument('end',type=date.fromisoformat)
    ap.add_argument('--rolling',type=int,default=7)
    a=ap.parse_args()
    try: print(json.dumps(report(a.rdb,a.site,a.start,a.end,a.rolling),indent=2,allow_nan=False))
    except (OSError,ValueError,InvalidOperation,OverflowError) as err: print(err,file=sys.stderr); return 2
    return 0

if __name__=='__main__': raise SystemExit(main())
