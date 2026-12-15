"""Compare saved EIA-style generation heat rates using exact conversion."""
from fractions import Fraction as F
import json,sys,re

def review(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=1000:raise ValueError('expected 1 to 1000 annual rows')
    series={}
    seen=set()
    for row in rows:
        if not isinstance(row,list) or len(row)!=3:raise ValueError('expected [year,series,Btu_per_net_kWh]')
        y,s,v=row
        if type(y) is not int or not 1900<=y<=9999 or not isinstance(s,str) or not re.fullmatch(r'[a-z][a-z0-9_]{0,31}',s) or type(v) is not int or not 3412<=v<=1000000:
            raise ValueError('invalid annual rate, label, or units')
        if (y,s) in seen:raise ValueError('duplicate year and series')
        seen.add((y,s));series.setdefault(s,[]).append((y,v))
    out={}
    for s,records in sorted(series.items()):
        out[s]=[];prev=None
        for y,v in sorted(records):
            rate=F(341200,v)
            contiguous=prev and prev[0]==y-1
            out[s].append({'year':y,'heat_rate_btu_per_net_kwh':v,'apparent_efficiency_percent':str(rate),
            'year_over_year_percentage_points':str(rate-prev[1]) if contiguous else None})
            prev=y,rate
    return {'series':out}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: heatrateledger.py rows.json')
        with open(sys.argv[1],'rb') as f:r=f.read(200001)
        if len(r)>200000:raise ValueError('file too large')
        print(json.dumps(review(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
