import argparse,csv,hashlib,io,json,re,sys
from decimal import Decimal
from pathlib import Path

def reconcile(raw, state, start, end, reference=None):
    if not re.fullmatch(r'\d{2}',state) or not 2020<=start<end<=2099: raise ValueError('invalid state FIPS or year range')
    # Bureau vintage files include geographic names encoded in ISO-8859-1.
    data=csv.DictReader(io.StringIO(raw.decode('latin-1').lstrip('ï»¿')))
    columns=(f'POPESTIMATE{start}',f'POPESTIMATE{end}')
    required={'SUMLEV','STATE','COUNTY','STNAME','CTYNAME',*columns}
    if not data.fieldnames or not required<=set(data.fieldnames) or len(set(data.fieldnames))!=len(data.fieldnames):
        raise ValueError('required columns absent or duplicated')
    total=None; counties={}
    def numbers(row):
        if not all(re.fullmatch(r'[0-9]+',row.get(k) or '') for k in columns): raise ValueError('invalid population count')
        return [int(row[k]) for k in columns]
    for row in data:
        if set(row)!=set(data.fieldnames) or None in row.values():raise ValueError('invalid CSV row width')
        if row['STATE']!=state:continue
        level=row['SUMLEV'].zfill(3)
        if level=='040':
            if total is not None or row['COUNTY']!='000':raise ValueError('invalid/duplicate state total')
            total=numbers(row); name=row['STNAME']
        elif level=='050':
            key=row['COUNTY']
            if not re.fullmatch(r'\d{3}',key) or key=='000' or key in counties: raise ValueError('invalid/duplicate county code')
            a,b=numbers(row)
            counties[key]=dict(fips=state+key,county=row['CTYNAME'],start=a,end=b,change=b-a)
    if total is None or not counties:raise ValueError('complete comparison requires official state row and county rows')
    external=None
    if reference is not None:
        rr=csv.DictReader(io.StringIO(reference.decode('latin-1').lstrip('ï»¿')))
        if not {'SUMLEV','STATE',*columns}<=set(rr.fieldnames or []):raise ValueError('invalid independent state reference columns')
        candidates=[row for row in rr if row['STATE']==state and row['SUMLEV'].zfill(3)=='040']
        if len(candidates)!=1: raise ValueError('expected one independent state row')
        external=numbers(candidates[0])
    amounts=list(counties.values()); sums=[sum(r[k] for r in amounts) for k in ('start','end')]
    changes=total[1]-total[0]; residual=[s-t for s,t in zip(sums,total)]
    key=lambda r:(-abs(r['change']),r['fips'])
    return dict(state_fips=state,state=name,start_year=start,end_year=end,unit='persons',source_sha256=hashlib.sha256(raw).hexdigest(),
                reference_sha256=None if reference is None else hashlib.sha256(reference).hexdigest(),
                counties=len(counties),state_totals=total,county_sums=sums,county_minus_state=residual,
                state_reference_totals=external,reference_matches_state=None if external is None else external==total,
                reconciled=residual==[0,0] and (external is None or external==total),
                state_change=changes,state_change_percent=None if total[0]==0 else round(float(Decimal(changes)*100/total[0]),6),
                growing_counties=sum(r['change']>0 for r in amounts),declining_counties=sum(r['change']<0 for r in amounts),
                unchanged_counties=sum(r['change']==0 for r in amounts),county_details=sorted(amounts,key=key))
def main():
    p=argparse.ArgumentParser(description='Reconcile same-vintage Census county population estimates against state totals.')
    p.add_argument('county_input',type=Path);p.add_argument('state');p.add_argument('start',type=int);p.add_argument('end',type=int)
    p.add_argument('--reference',type=Path,help='separate Census file for the same vintage')
    a=p.parse_args()
    try: print(json.dumps(reconcile(a.county_input.read_bytes(),a.state,a.start,a.end,
                                    None if a.reference is None else a.reference.read_bytes()),indent=2))
    except (ValueError,OSError) as e:print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__': raise SystemExit(main())
