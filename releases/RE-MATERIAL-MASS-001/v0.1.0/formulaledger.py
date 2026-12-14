import argparse,csv,hashlib,io,json,re,sys
from collections import Counter
from decimal import Decimal,InvalidOperation
from pathlib import Path
ELEMENT=re.compile(r'[A-Z][a-z]?')
TOKEN=re.compile(r'[A-Z][a-z]?|[1-9][0-9]{0,5}|[()]')

def parse(formula):
    if not 1<=len(formula)<=128: raise ValueError('formula length must be 1–128 characters')
    total=Counter()
    for part_number,part in enumerate(re.split('[.·]',formula)):
        tokens=TOKEN.findall(part)
        if not tokens or ''.join(tokens)!=part:raise ValueError(f'invalid formula segment: {part}')
        i=0; scale=1
        if tokens[0].isdigit():
            if part_number==0:raise ValueError('coefficient allowed only after hydrate separator')
            scale=int(tokens[0]);i=1
        def number():
            nonlocal i
            if i<len(tokens) and tokens[i].isdigit():
                i+=1
                return int(tokens[i-1])
            return 1
        def group(depth):
            nonlocal i
            if depth>8: raise ValueError('groups nested more than eight levels')
            counts=Counter()
            while i<len(tokens) and tokens[i]!=')':
                token=tokens[i];i+=1
                if token=='(':
                    inside=group(depth+1)
                    if i==len(tokens) or tokens[i]!=')':raise ValueError('unclosed group')
                    i+=1
                    n=number()
                    for k,m in inside.items(): counts[k]+=m*n
                elif ELEMENT.fullmatch(token): counts[token]+=number()
                else:raise ValueError('expected element or opening group')
                if sum(counts.values())>10**7:raise ValueError('too many atom units')
            if not counts:raise ValueError('empty formula group or hydrate segment')
            return counts
        inner=group(0)
        if i!=len(tokens):raise ValueError('unexpected closing group')
        for k,n in inner.items():total[k]+=n*scale
        if sum(total.values())>10**7:raise ValueError('too many atom units')
    return total

def read_table(raw):
    f=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
    if f.fieldnames!=['symbol','low','high','kind','nist_raw']:raise ValueError('unexpected atomic table schema')
    result={}
    for row in f:
        if set(row)!=set(f.fieldnames) or None in row.values():raise ValueError('invalid table row')
        symbol=row['symbol'];a,b=Decimal(row['low']),Decimal(row['high'])
        if not ELEMENT.fullmatch(symbol) or symbol in result or not a.is_finite() or not b.is_finite() or not 0<a<=b<1000 or row['kind'] not in ('standard-interval','central-value'):
            raise ValueError('invalid or duplicate atomic weight row')
        if (a==b)!=(row['kind']=='central-value'):raise ValueError('inconsistent atomic weight kind')
        result[symbol]=(a,b,row['kind'],row['nist_raw'])
    if not result:raise ValueError('empty atomic weight table')
    return result

def calculate(raw,formulas):
    weights=read_table(raw)
    results=[]
    for f in formulas:
        counts=parse(f);rows=[];lo=hi=Decimal(0)
        for symbol,n in sorted(counts.items()):
            if symbol not in weights:raise ValueError(f'atomic weight absent for {symbol}')
            a,b,kind,cited=weights[symbol]
            lo+=a*n;hi+=b*n
            rows.append(dict(symbol=symbol,atoms=n,kind=kind,source_value=cited,low_contribution=str(a*n),high_contribution=str(b*n)))
        results.append(dict(formula=f,low_g_per_mol=str(lo),high_g_per_mol=str(hi),elements=rows))
    return dict(table_sha256=hashlib.sha256(raw).hexdigest(),results=results)

def main():
    p=argparse.ArgumentParser(description='Audit ordinary material formula weights against a local standard atomic-weight table.')
    p.add_argument('table',type=Path); p.add_argument('formula',nargs='+')
    a=p.parse_args()
    try:print(json.dumps(calculate(a.table.read_bytes(),a.formula),indent=2,ensure_ascii=True))
    except (ValueError,OSError,InvalidOperation) as e:print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
