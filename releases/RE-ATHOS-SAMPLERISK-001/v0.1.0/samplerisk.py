"""Exact minimum synthetic holdout sample plan for predeclared error allowances."""
import argparse,json,re
from fractions import Fraction as F
from math import comb
from pathlib import Path

def fraction(x):
    if isinstance(x,str) and re.fullmatch(r'[0-9]{1,5}(?:/[1-9][0-9]{0,3}|\.[0-9]{1,4})?',x):
        r=F(x)
        if 0<r<1:return r
    raise ValueError('expected rational string strictly between zero and one')
def cdf(n,k,p):
    a,b=p.numerator,p.denominator
    return F(sum(comb(n,j)*a**j*(b-a)**(n-j) for j in range(k+1)),b**n)
def solve(x):
    if not isinstance(x,dict) or set(x)!={'confidence','groups'}:raise ValueError('expected confidence and groups')
    conf=fraction(x['confidence']);groups=x['groups']
    if not isinstance(groups,list) or not 1<=len(groups)<=4:raise ValueError('expected 1–4 groups')
    specs=[]
    for g in groups:
        if not isinstance(g,list) or len(g)!=3:raise ValueError('expected [error_rate,allowed_errors,max_samples]')
        p,k,maxn=g;p=fraction(p)
        if type(k) is not int or type(maxn) is not int or not 0<=k<=10 or not k<maxn<=100:
            raise ValueError('require 0–10 errors and more samples, capped at 100')
        specs.append((p,k,maxn))
    # total N -> least summed per-claim null tail, plus attaining allocation
    dp={0:(F(0),())}
    for p,k,m in specs:
        nxt={}
        choices=[(n,cdf(n,k,p)) for n in range(k+1,m+1)]
        for t,(score,allocation) in dp.items():
            for n,tail in choices:
                cand=(score+tail,allocation+(n,))
                if t+n not in nxt or cand<nxt[t+n]:nxt[t+n]=cand
        dp=nxt
    best=next((t for t in sorted(dp) if dp[t][0]<=1-conf),None)
    def stamp(t):
        if t not in dp:return None
        v,a=dp[t]
        return dict(total_samples=t,allocation=list(a),sum_null_tails=str(v),
                    tails=[str(cdf(n,k,p)) for n,(p,k,_) in zip(a,specs)])
    return dict(feasible=best is not None,confidence=str(conf),plan=stamp(best),
        preceding=stamp(best-1) if best is not None else stamp(max(dp)))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(4097)
        if len(raw)>4096:raise ValueError('input exceeds 4096 bytes')
        r=solve(json.loads(raw))
    except (OSError,ValueError,RecursionError) as e:p.exit(2,f'samplerisk: {e}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
