import argparse, csv, hashlib, io, json, sys
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIELDS=['date']+[f'kp{i}' for i in range(1,9)]+[f'ap{i}' for i in range(1,9)]+['daily_ap','definitive']
LEVELS={Decimal(i)/1000 for i in range(0,9001) if i%1000 in (0,333,667)}

def analyze(raw,start,end,threshold):
    if not start<=end or (end-start).days>3660 or threshold not in LEVELS:
        raise ValueError('invalid period or Kp threshold; use GFZ three-decimal Kp levels')
    rows={}
    f=csv.DictReader(io.StringIO(raw.decode('utf-8')))
    if f.fieldnames!=FIELDS: raise ValueError('unexpected CSV fields')
    for line,row in enumerate(f,2):
        if set(row)!=set(FIELDS) or None in row.values(): raise ValueError(f'invalid row width on line {line}')
        d=date.fromisoformat(row['date'])
        if not start<=d<=end: continue
        if d in rows: raise ValueError(f'duplicate UTC day {d}')
        kp=[Decimal(row[f'kp{i}']) for i in range(1,9)]
        ap=[int(row[f'ap{i}']) for i in range(1,9)]
        daily=int(row['daily_ap']); definitive=row['definitive']
        if definitive not in ('0','1','2') or any(v not in LEVELS and v!=-1 for v in kp):
            raise ValueError(f'invalid index {d}')
        if min(ap+[daily]) < -1 or max(ap+[daily]) > 400: raise ValueError(f'invalid ap value {d}')
        rows[d]=(kp,ap,daily,definitive)
    gaps=[]; days=[]; mismatches=[]; episodes=[]; run=None; slots=0
    for i in range((end-start).days+1):
        d=start+timedelta(days=i)
        if d not in rows or rows[d][-1]=='0':
            gaps.append({'date':str(d),'reason':'absent' if d not in rows else 'not-definitive'})
            run=None; continue
        kp,ap,daily,_=rows[d]; valid_ap=-1 not in ap; expected=(sum(ap)+4)//8 if valid_ap else None
        if expected is not None and daily!=-1 and daily!=expected:
            mismatches.append({'date':str(d),'reported':daily,'computed':expected})
        days.append({'date':str(d),'reported_daily_ap':None if daily==-1 else daily,'computed_daily_ap':expected,
                     'known_intervals':sum(x!=-1 for x in kp)})
        for j,x in enumerate(kp):
            ts=f'{d}T{3*j:02}:00Z'
            if x==-1:
                gaps.append({'start':ts,'reason':'missing-kp'})
            else: slots+=1
            if x<threshold:
                run=None; continue
            if run is None:
                run={'first_start':ts,'last_start':ts,'intervals':0,'peak_kp':0.}
                episodes.append(run)
            run['last_start']=ts;run['intervals']+=1;run['peak_kp']=max(run['peak_kp'],float(x))
    return dict(source_sha256=hashlib.sha256(raw).hexdigest(),start=str(start),end=str(end),threshold=float(threshold),known_kp_intervals=slots,
                gaps=gaps,days=days,ap_mismatches=mismatches,episodes=episodes)

def main():
    p=argparse.ArgumentParser(description='Audit saved historical GFZ Kp/ap/Ap rows and group continuous three-hour threshold events.')
    p.add_argument('input',type=Path); p.add_argument('start',type=date.fromisoformat); p.add_argument('end',type=date.fromisoformat)
    p.add_argument('--threshold',type=Decimal,default=Decimal(5))
    a=p.parse_args()
    try: print(json.dumps(analyze(a.input.read_bytes(),a.start,a.end,a.threshold),indent=2,allow_nan=False))
    except (ValueError,OSError,InvalidOperation) as e: print(str(e),file=sys.stderr); return 2
    return 0
if __name__=='__main__': raise SystemExit(main())
