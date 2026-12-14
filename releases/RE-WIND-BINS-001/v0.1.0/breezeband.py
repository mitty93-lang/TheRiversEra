import argparse,bisect,csv,json,io,re,sys,hashlib
from datetime import datetime
from fractions import Fraction as F
from pathlib import Path
STARTS=[0,1,4,7,11,17,22,28,34,41,48,56,64]
def audit(raw):
    rows=csv.reader(io.StringIO(raw.decode('utf-8-sig')))
    if next(rows,[])!=['utc','wspd_mps']:raise ValueError('expected utc,wspd_mps')
    records=[];counts=[0]*13;prev=''
    for r in rows:
        if len(r)!=2:raise ValueError('invalid row size')
        t,x=r
        if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z',t) or t<=prev:raise ValueError('invalid or unordered UTC observation')
        datetime.strptime(t,'%Y-%m-%dT%H:%MZ');prev=t
        if x in ('','MM','99.0','99.00','99'):
            records.append(dict(utc=t,wspd_mps=None,rounded_knots=None,beaufort=None));continue
        if not re.fullmatch(r'[0-9]{1,2}(?:\.[0-9]{1,4})?',x): raise ValueError('invalid wind speed')
        k=int(F(x)*F(900,463)+F(1,2));b=bisect.bisect_right(STARTS,k)-1
        counts[b]+=1;records.append(dict(utc=t,wspd_mps=x,rounded_knots=k,beaufort=b))
    if not records:raise ValueError('no observations')
    return dict(source_sha256=hashlib.sha256(raw).hexdigest(),counts_force_0_through_12=counts,missing=len(records)-sum(counts),records=records)
def main():
 p=argparse.ArgumentParser();p.add_argument('csv',type=Path);a=p.parse_args()
 try:print(json.dumps(audit(a.csv.read_bytes()),indent=2))
 except (ValueError,OSError) as e:print(e,file=sys.stderr);return 2
 return 0
if __name__=='__main__':raise SystemExit(main())
