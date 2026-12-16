"""Enumerate bell recurrence basis schedules and exact fidelity/yield frontier."""
from itertools import product
from pathlib import Path
import runpy,sys,json
from fractions import Fraction as F
B=runpy.run_path(str(Path(__file__).with_name('belldistill.py')))
AX=((0,1,2,3),(0,2,3,1),(0,3,1,2))
def one(a,k):
    order=AX[k]
    y,b=B['step']([a[i] for i in order],[a[i] for i in order])
    return y,tuple(b[order.index(i)] for i in range(4))
def solve(c):
    if not isinstance(c,dict) or set(c)!={'bell','rounds'}:raise ValueError('expected bell and rounds')
    v=c['bell'];n=c['rounds']
    if type(n)!=int or not 1<=n<=4 or not isinstance(v,list) or len(v)!=4 or any(type(x) not in (str,int) or len(str(x))>20 for x in v):raise ValueError('expect four probabilities and 1–4 rounds')
    a=tuple(map(F,v))
    if min(a)<0 or sum(a)!=1:raise ValueError('invalid distribution')
    out={}
    for seq in product(range(3),repeat=n):
        p=a;rate=F(1)
        for i in seq:
            y,p=one(p,i);rate*=y/2
        out.setdefault((rate,p[0]),seq)
    best=F(-1);rows=[]
    for rate,w in sorted(out,reverse=True):
        if w<=best:continue
        best=w
        rows.append(dict(raw_pair_yield=str(rate),bell_identity=str(w),bases=list(out[(rate,w)])))
    return dict(schedules=3**n,frontier=rows)
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON path')
        with open(sys.argv[1],'rb') as f:d=f.read(4097)
        if len(d)>4096:raise ValueError('input exceeds 4 KiB')
        print(json.dumps(solve(json.loads(d)),indent=2))
    except (ValueError,TypeError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
