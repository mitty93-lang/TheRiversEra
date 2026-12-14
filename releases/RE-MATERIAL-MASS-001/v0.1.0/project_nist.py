"""Extract ordinary-material atomic-weight facts from a saved NIST HTML response."""
import argparse,csv,re,sys
from pathlib import Path
SYMBOLS=set('H C N O Na Mg Al Si P S Cl K Ca Ti Fe Zn Cu'.split())
def extract(text):
    weights={}
    for m in re.finditer(r'^Atomic Symbol = ([A-Z][a-z]?)\s*\n(?:[^\n]*\n){0,6}?Standard Atomic Weight = ([^\n]+)',text,re.M):
        symbol,value=m.groups()
        if symbol not in SYMBOLS:continue
        value=value.strip()
        if symbol in weights and weights[symbol]!=value:raise ValueError('conflicting repeated atom table rows')
        weights[symbol]=value
    if weights.keys()!=SYMBOLS: raise ValueError(f'missing atomic facts: {sorted(SYMBOLS-weights.keys())}')
    for symbol,value in sorted(weights.items()):
        if r:=re.fullmatch(r'\[([0-9.]+),\s*([0-9.]+)\]',value):
            yield symbol,r[1],r[2],'standard-interval',value
        elif r:=re.fullmatch(r'([0-9.]+)(?:\([0-9]+\))?',value):
            yield symbol,r[1],r[1],'central-value',value
        else:raise ValueError(f'unrecognized source value for {symbol}')
def main():
    p=argparse.ArgumentParser();p.add_argument('original',type=Path);arg=p.parse_args()
    w=csv.writer(sys.stdout,lineterminator='\n')
    rows=list(extract(arg.original.read_text(encoding='utf-8')))
    w.writerow(['symbol','low','high','kind','nist_raw']);w.writerows(rows)
if __name__=='__main__':main()
