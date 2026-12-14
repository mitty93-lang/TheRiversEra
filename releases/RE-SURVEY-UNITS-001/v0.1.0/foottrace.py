import argparse,csv,hashlib,io,json,re,sys
from decimal import Decimal,localcontext
from fractions import Fraction
from pathlib import Path
UNITS={'ft':(1,1),'sq-ft':(2,1),'acre':(2,43560),'acre-ft':(3,43560)}
FOOT={'international':Fraction(381,1250),'us-survey':Fraction(1200,3937)}
def convert(raw):
    rows=csv.reader(io.StringIO(raw.decode('utf-8-sig')))
    if next(rows,[])!=['id','value','unit','basis']:raise ValueError('expected id,value,unit,basis')
    out=[];seen=set()
    for i,row in enumerate(rows,2):
        if len(row)!=4:raise ValueError(f'wrong column count at line {i}')
        label,value,unit,basis=row
        if not label or label in seen or unit not in UNITS or basis not in FOOT or not re.fullmatch(r'[+-]?[0-9]{1,20}(?:\.[0-9]{1,18})?',value):
            raise ValueError(f'invalid or duplicate record at line {i}; foot basis must be explicit')
        seen.add(label);n,f=UNITS[unit]
        exact=Fraction(value)*f*FOOT[basis]**n
        alternate=Fraction(value)*f*FOOT['us-survey' if basis=='international' else 'international']**n
        def fmt(x):
            with localcontext() as ctx:
                ctx.prec=50
                return str((Decimal(x.numerator)/Decimal(x.denominator)).quantize(Decimal('0.000000000001')))
        out.append(dict(id=label,basis=basis,unit=unit,si_unit={1:'m',2:'m2',3:'m3'}[n],si=fmt(exact),
           exact_si=f'{exact.numerator}/{exact.denominator}',other_basis_si=fmt(alternate),other_minus_selected_si=fmt(alternate-exact)))
    return dict(input_sha256=hashlib.sha256(raw).hexdigest(),records=out)
def main():
    p=argparse.ArgumentParser(description='Review explicit legacy survey-foot versus international-foot archival measurements.')
    p.add_argument('csv',type=Path);a=p.parse_args()
    try: print(json.dumps(convert(a.csv.read_bytes()),indent=2))
    except (OSError,ValueError,ArithmeticError) as e: print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
