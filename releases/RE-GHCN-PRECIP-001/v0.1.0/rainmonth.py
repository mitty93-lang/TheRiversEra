"""Review NOAA GHCN-Daily PRCP fixed-width rows and distinguish partial months."""
from calendar import monthrange
import json,re,sys

def audit(text):
    out=[]
    seen=set()
    for line in text.splitlines():
        if len(line)!=269 or not re.fullmatch(r'[A-Z0-9]{11}[0-9]{6}PRCP',line[:21]):
            raise ValueError('expected 269-character GHCN-Daily PRCP records')
        station=line[:11]; y,m=int(line[11:15]),int(line[15:17])
        if not 1<=y<=9999 or not 1<=m<=12 or (station,y,m) in seen:raise ValueError('invalid or duplicate station-month')
        seen.add((station,y,m)); count=monthrange(y,m)[1]
        days=[]
        total=0; accepted=0; trace=0
        for i in range(31):
            r=line[21+i*8:29+i*8]
            value=r[:5].strip()
            if not re.fullmatch(r'-?[0-9]+',value) or not re.fullmatch(r'[A-Z0-9 ]{3}',r[5:]):
                raise ValueError('invalid daily slot')
            n=int(value)
            if i>=count:
                if n!=-9999:raise ValueError('observation outside calendar month')
                continue
            flag,q,source=r[5:]
            if n<0 and n!=-9999:raise ValueError('invalid negative daily rainfall')
            status='missing' if n==-9999 else 'quality_excluded' if q!=' ' else 'measurement_review' if flag not in (' ','T') else 'accepted'
            if status=='accepted':
                if flag=='T' and n!=0:raise ValueError('trace daily rainfall must have zero numeric value')
                accepted+=1;total+=n;trace+=flag=='T'
            days.append({'date':f'{y:04d}-{m:02d}-{i+1:02d}','tenths_mm':None if n==-9999 else n,
                        'measurement_flag':flag.strip(),'quality_flag':q.strip(),'source_flag':source.strip(),'status':status})
        out.append({'station':station,'month':f'{y:04d}-{m:02d}','days':days,
                    'accepted_days':accepted,'trace_days':trace,'accepted_total_tenths_mm':total,
                    'complete_total_tenths_mm':total if accepted==count else None})
    if not out:raise ValueError('no precipitation records')
    return {'months':out}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: rainmonth.py station-month.dly')
        with open(sys.argv[1],'rb') as f:r=f.read(1000001)
        if len(r)>1000000:raise ValueError('input too large')
        print(json.dumps(audit(r.decode('ascii')),sort_keys=True))
    except (OSError,ValueError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
