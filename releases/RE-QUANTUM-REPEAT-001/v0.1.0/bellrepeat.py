"""Compare exact classical correction repeat counts in simulated teleportation."""
import argparse, collections, json, runpy
from fractions import Fraction as F
from pathlib import Path

source=runpy.run_path(str(Path(__file__).with_name('bellsignal.py')))
dist=source['dist']

def majority(p, t, n):
    states={(i,i&1,i>>1):w for i,w in enumerate(p) if w}
    for _ in range(n-1):
        follow=collections.defaultdict(F)
        for (i,a,b),w in states.items():
            for j,z in enumerate(t[i]):
                if z:follow[j,a+(j&1),b+(j>>1)]+=w*z
        states=follow
    q=[F(0)]*4
    for (_,a,b),w in states.items():q[int(2*a>n)+2*int(2*b>n)]+=w
    return q

def solve(c):
    if not isinstance(c,dict) or set(c)!={'bell','initial','transition','repeats'}:
        raise ValueError('expected bell, initial, transition and repeats')
    bell,p=dist(c['bell'],4),dist(c['initial'],4)
    raw,n=c['transition'],c['repeats']
    if not isinstance(raw,list) or len(raw)!=4:raise ValueError('expected four transition rows')
    if not isinstance(n,list) or not n or any(type(k) is not int or k not in range(1,16,2) for k in n) or len(set(n))!=len(n):
        raise ValueError('expected distinct odd repeat counts from 1 through 15')
    t=list(map(lambda r:dist(r,4),raw))
    def assess(m):
        q,axes=source['channel'](bell,m)
        return dict(correction_error=m,effective_pauli=q,average=(1+2*q[0])/3,worst=(1+min(axes))/2)
    return {k:dict(transmitted_bits=2*k,markov=assess(majority(p,t,k)),iid=assess(majority(p,[p]*4,k))) for k in sorted(n)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(16385)
        if len(raw)>16384:raise ValueError('input exceeds 16 KiB')
        result=solve(json.loads(raw))
    except (ValueError,OSError,RecursionError) as e:p.exit(2,f'bellrepeat: {e}\n')
    print(json.dumps(result,indent=2,default=str))
if __name__=='__main__':main()
