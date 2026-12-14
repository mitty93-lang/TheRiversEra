import argparse, csv, hashlib, io, json, re, sys
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

def read_gauge(raw,site,start,end):
    if not re.fullmatch(r'[0-9]{8,15}',site): raise ValueError('USGS site identifier must be numeric')
    rows=csv.reader((l for l in io.StringIO(raw.decode('utf-8-sig')) if l.strip() and not l.startswith('#')),delimiter='\t')
    header=next(rows,[])
    values=[c for c in header if re.fullmatch(r'\d+_00060_00003',c)]
    if len(values)!=1 or len(set(header))!=len(header) or not {'agency_cd','site_no','datetime',values[0]+'_cd'}<=set(header):
        raise ValueError('expected one USGS daily mean discharge column and qualifier')
    fmt=next(rows,[])
    if len(fmt)!=len(header) or not all(re.fullmatch(r'\d+[snd]',x) for x in fmt):
        raise ValueError('invalid RDB format descriptor')
    data={}
    for r in rows:
        if len(r)!=len(header):raise ValueError('invalid RDB row width')
        x=dict(zip(header,r))
        if x['agency_cd']!='USGS' or x['site_no']!=site:raise ValueError(f'file does not contain only requested station {site}')
        d=date.fromisoformat(x['datetime'])
        if not start<=d<=end:continue
        if d in data:raise ValueError(f'duplicate date {d} at {site}')
        v=x[values[0]].strip(); flags=sorted(set(z.strip() for z in x[values[0]+'_cd'].split(',') if z.strip()))
        if v and v not in ('-999','-999999'):
            n=Decimal(v)
            if not n.is_finite() or n<0 or n>10**9:raise ValueError(f'invalid discharge {d} at {site}')
        else:n=None
        data[d]=(n,flags)
    return data

def study(a,b,left,right,start,end,include_estimates=False):
    if not start<=end or (end-start).days>3660 or left==right: raise ValueError('invalid dates or identical station identifiers')
    x=read_gauge(a,left,start,end);y=read_gauge(b,right,start,end)
    out=[];paired=[];estimates=0
    def obs(z):
        if z is None:return None,[],'absent'
        v,flags=z
        if v is None:return None,flags,'missing-value'
        if 'A' not in flags or 'P' in flags:return v,flags,'not-approved'
        if any(f not in {'A','e'} for f in flags):return v,flags,'unrecognized-qualifier'
        if 'e' in flags:return v,flags,'estimated'
        return v,flags,'approved'
    def as_float(v):
        return None if v is None else round(float(v),6)
    allowed={'approved','estimated'} if include_estimates else {'approved'}
    for i in range((end-start).days+1):
        d=start+timedelta(days=i)
        va,fa,sa=obs(x.get(d));vb,fb,sb=obs(y.get(d))
        match=sa in allowed and sb in allowed
        v=vb-va if match else None
        out.append(dict(date=str(d),left_flow_cfs=as_float(va),left_qualifiers=fa,left_status=sa,right_flow_cfs=as_float(vb),
                        right_qualifiers=fb,right_status=sb,paired_delta_cfs=as_float(v)))
        if match:
            paired.append((va,vb,v,d))
            estimates+=int('estimated' in (sa,sb))
    n=len(paired)
    agg=lambda k: sum((p[k] for p in paired),Decimal(0))
    greatest=max(paired,key=lambda p:abs(p[2]),default=None)
    return dict(left_site=left,right_site=right,source_sha256=[hashlib.sha256(v).hexdigest() for v in (a,b)],flow_unit='ft3/s',
        expected_days=len(out),paired_days=n,excluded_days=len(out)-n,include_approved_estimates=include_estimates,paired_days_with_estimates=estimates,
        paired_left_mean_cfs=as_float(agg(0)/n) if n else None,paired_right_mean_cfs=as_float(agg(1)/n) if n else None,
        paired_mean_right_minus_left_cfs=as_float(agg(2)/n) if n else None,
        mean_absolute_difference_cfs=as_float(sum((abs(p[2]) for p in paired),Decimal(0))/n) if n else None,
        greatest_absolute_difference=None if greatest is None else dict(date=str(greatest[3]),right_minus_left_cfs=as_float(greatest[2])),
        observations=out)

def main():
    p=argparse.ArgumentParser(description='Compare saved daily discharge from two exact USGS gauge IDs.')
    p.add_argument('left_file',type=Path);p.add_argument('left_site');p.add_argument('right_file',type=Path);p.add_argument('right_site')
    p.add_argument('start',type=date.fromisoformat);p.add_argument('end',type=date.fromisoformat)
    p.add_argument('--include-approved-estimates',action='store_true')
    a=p.parse_args()
    try: print(json.dumps(study(a.left_file.read_bytes(),a.right_file.read_bytes(),a.left_site,a.right_site,a.start,a.end,a.include_approved_estimates),indent=2))
    except (OSError,ValueError,InvalidOperation) as e:print(str(e),file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
