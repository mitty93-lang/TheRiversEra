import argparse,csv,hashlib,io,json,re,sys
from pathlib import Path
from datetime import date
from decimal import Decimal as D
def audit(raw,base):
    row=csv.reader(io.StringIO(raw.decode('utf-8-sig')))
    if next(row,[])!=['month','series','index']:raise ValueError('expected month,series,index')
    series={}
    for i,x in enumerate(row,2):
        if len(x)!=3 or not re.fullmatch(r'[0-9]{4}-(?:0[1-9]|1[0-2])',x[0]) or x[1]!='CUUR0000SA0' or not re.fullmatch(r'[0-9]{1,9}(?:\.[0-9]{1,9})?',x[2]):
            raise ValueError(f'invalid all-items unadjusted CPI-U record {i}')
        m=date.fromisoformat(x[0]+'-01')
        if m in series or D(x[2])<=0:raise ValueError(f'duplicate month or nonpositive index at row {i}')
        series[m]=D(x[2])
    m=date.fromisoformat(base+'-01')
    if m not in series:raise ValueError('base month is absent')
    records=[];previous=None
    q=lambda x:str(x.quantize(D('.000001')))
    for d,v in sorted(series.items()):
        n=d.year*12+d.month
        yago=d.replace(year=d.year-1) if d.year>1 else None
        records.append(dict(month=d.isoformat()[:7],index=str(v),rebased_100=q(v/series[m]*100),
           same_month_year_ago_percent=None if yago not in series else q((v/series[yago]-1)*100),
           missing_months_after_prior=None if previous is None else n-previous-1))
        previous=n
    return dict(input_sha256=hashlib.sha256(raw).hexdigest(),base_month=base,records=records)
def main():
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('base_month');a=p.parse_args()
    try: print(json.dumps(audit(a.input.read_bytes(),a.base_month),indent=2))
    except (ValueError,OSError,ArithmeticError) as e:print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
