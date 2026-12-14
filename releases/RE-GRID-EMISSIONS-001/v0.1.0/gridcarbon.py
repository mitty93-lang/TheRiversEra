import argparse,csv,hashlib,io,json,re,sys
from decimal import Decimal,InvalidOperation
from pathlib import Path
HEADER=['year','subregion','generation_mwh','co2_short_tons','published_lb_per_mwh']
LB_PER_TON=Decimal(2000)
KG_PER_LB=Decimal('0.45359237')
D6=Decimal('0.000001')

def number(text):
    q=Decimal(text)
    if not q.is_finite() or q<0 or q>10**15:raise ValueError('invalid nonnegative numeric field')
    return q
def parse(raw):
    reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
    if reader.fieldnames!=HEADER:raise ValueError('unexpected EPA projection schema')
    records={}
    for line,row in enumerate(reader,2):
        if set(row)!=set(HEADER) or None in row.values():raise ValueError(f'invalid CSV row width at line {line}')
        code=row['subregion'];year=int(row['year'])
        key=year,code
        if not re.fullmatch(r'[A-Z0-9]{4}',code) or not 1990<=year<=2099 or key in records:
            raise ValueError(f'invalid or duplicate year/subregion at line {line}')
        gen,mass,published=map(number,(row[k] for k in HEADER[2:]))
        if gen<=0:raise ValueError(f'generation must be positive at line {line}')
        records[key]=(gen,mass,published)
    if not records:raise ValueError('empty inventory')
    return records

def ledger(raw,year,codes=None):
    rows=parse(raw)
    codes=sorted(k[1] for k in rows if k[0]==year) if codes is None else codes
    if not codes or len(codes)!=len(set(codes)):raise ValueError('request must contain unique subregions for a present year')
    details=[]; total_gen=total_mass=rate_sum=Decimal(0)
    f=lambda v: str(v.quantize(D6))
    for code in sorted(codes):
        if (year,code) not in rows:raise ValueError(f'unknown subregion/year: {code} {year}')
        generation,mass,supplied=rows[year,code]
        rate=mass*LB_PER_TON/generation
        residual=rate-supplied
        details.append(dict(subregion=code,generation_mwh=str(generation),co2_short_tons=str(mass),
                            recalculated_lb_per_mwh=f(rate),published_lb_per_mwh=str(supplied),delta_lb_per_mwh=f(residual),
                            matches_within_point_one_lb_per_mwh=abs(residual)<=Decimal('.1')))
        total_gen+=generation;total_mass+=mass;rate_sum+=rate
    weighted=total_mass*LB_PER_TON/total_gen
    return dict(source_sha256=hashlib.sha256(raw).hexdigest(),year=year,selected_subregions=len(details),
                generation_mwh=str(total_gen),co2_short_tons=str(total_mass),generation_weighted_lb_per_mwh=f(weighted),
                generation_weighted_kg_per_mwh=f(weighted*KG_PER_LB),unweighted_mean_lb_per_mwh=f(rate_sum/len(codes)),
                subregions=details)
def main():
    p=argparse.ArgumentParser(description='Reconcile archived EPA eGRID CO2 intensity using annual power generation and emissions.')
    p.add_argument('input',type=Path);p.add_argument('year',type=int);p.add_argument('--subregion',action='append')
    a=p.parse_args()
    try:print(json.dumps(ledger(a.input.read_bytes(),a.year,a.subregion),indent=2))
    except (OSError,ValueError,InvalidOperation) as e:print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
