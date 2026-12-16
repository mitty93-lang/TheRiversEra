"""Size a finite fixed-depth Bell purification batch with an exact success target."""
from math import comb
from pathlib import Path
from functools import lru_cache
from fractions import Fraction as F
import runpy,sys,json
B=runpy.run_path(str(Path(__file__).with_name('belldistill.py')))
@lru_cache(None)
def binom(n,p):
    return tuple(F(comb(n,k))*p**k*(1-p)**(n-k) for k in range(n+1))
def outcome(n,probs):
    counts={n:F(1)}
    for p in probs:
        nxt={}
        for x,w in counts.items():
            for k,z in enumerate(binom(x//2,p)):
                if z:nxt[k]=nxt.get(k,F(0))+w*z
        counts=nxt
    return counts
def solve(c):
    fields='first second rounds target_pairs target_probability maximum_raw_pairs'.split()
    if not isinstance(c,dict) or set(c)!=set(fields):raise ValueError('unexpected fields')
    n=c['maximum_raw_pairs'];x=c['target_pairs'];r=c['rounds'];v=c['target_probability']
    if type(n)!=int or type(x)!=int or not 0<=n<=192 or not 1<=x<=96 or type(r)!=int or not 1<=r<=3 or type(v) not in (int,str) or len(str(v))>20:raise ValueError('invalid bounded target')
    goal=F(v)
    if not 0<goal<=1:raise ValueError('target probability outside (0,1]')
    chart=B['solve']({k:c[k] for k in fields[:3]})
    prob=tuple(F(row['acceptance']) for row in chart)
    if len(prob)<r:prob+=(F(0),)*(r-len(prob))
    def evaluate(j):return sum((z for k,z in outcome(j,prob).items() if k>=x),F(0))
    if evaluate(n)<goal:return dict(feasible=False,maximum_achievable_probability=str(evaluate(n)))
    lo,hi=0,n
    while hi-lo>1:
        j=(lo+hi)//2
        if evaluate(j)>=goal:hi=j
        else:lo=j
    return dict(feasible=True,raw_pairs=hi,success_probability=str(evaluate(hi)),one_fewer_probability=str(evaluate(hi-1)),round_acceptance=list(map(str,prob)))
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON input')
        with open(sys.argv[1],'rb') as f:d=f.read(8193)
        if len(d)>8192:raise ValueError('input exceeds 8 KiB')
        print(json.dumps(solve(json.loads(d)),indent=2))
    except (ValueError,TypeError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
