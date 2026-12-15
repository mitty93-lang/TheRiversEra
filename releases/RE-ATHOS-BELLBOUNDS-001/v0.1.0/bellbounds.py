"""Sharp teleportation fidelity bounds from two classical error marginals."""
import argparse,json,re
from fractions import Fraction as F
from pathlib import Path

def prob(x):
    if type(x) is int and x in (0,1):return F(x)
    if isinstance(x,str) and re.fullmatch(r'[0-9]{1,6}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?',x):
        r=F(x)
        if 0<=r<=1:return r
    raise ValueError('probabilities must be bounded rational numbers in [0,1]')

def solve(cfg):
    if not isinstance(cfg,dict) or set(cfg)!={'flip_x','flip_z','bell'}:
        raise ValueError('expected flip_x, flip_z and bell')
    x,z=prob(cfg['flip_x']),prob(cfg['flip_z']); b=cfg['bell']
    if not isinstance(b,list) or len(b)!=4:raise ValueError('expected four Bell probabilities')
    b=list(map(prob,b))
    if sum(b)!=1:raise ValueError('Bell probabilities must sum to one')
    lo=max(0,x+z-1);hi=min(x,z)
    def at(q):
        c=[1-x-z+q,x-q,z-q,q]
        p=[sum(b[j]*c[j^k] for j in range(4)) for k in range(4)]
        axis=min((p[i],a) for i,a in [(1,'X'),(3,'Y'),(2,'Z')])
        return dict(joint_flip=q,distribution=c,average=(1+2*p[0])/3,
                    worst=p[0]+axis[0],worst_state='+'+axis[1])
    ends=[at(F(lo)),at(hi)]
    return json.loads(json.dumps(dict(joint_flip_range=[str(lo),str(hi)],
                    average_min=min(ends,key=lambda r:r['average']),
                    average_max=max(ends,key=lambda r:r['average']),
                    worst_min=min(ends,key=lambda r:r['worst']),
                    worst_max=max(ends,key=lambda r:r['worst']),
                    independent=at(x*z)),default=str))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f: raw=f.read(8193)
        if len(raw)>8192:raise ValueError('input exceeds 8 KiB')
        r=solve(json.loads(raw))
    except (ValueError,OSError,RecursionError) as e:p.exit(2,f'bellbounds: {e}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
