"""Conservative simultaneous Pauli fidelity confidence sets from synthetic shots."""
import argparse,json,runpy
from fractions import Fraction as F
from functools import lru_cache
from math import comb
from pathlib import Path
_grid=1000
inv=runpy.run_path(str(Path(__file__).with_name('_pauliinverse.py')))
@lru_cache(maxsize=8192)
def lower(k,n,a):
    if not k:return F(0)
    # Positive tail is increasing. Keep the grid endpoint outside the root.
    lo,hi=0,_grid
    scale=_grid**n
    while hi-lo>1:
        m=(lo+hi)//2
        tail=sum(comb(n,j)*m**j*(_grid-m)**(n-j) for j in range(k,n+1))
        if tail*a.denominator<=scale*a.numerator:lo=m
        else:hi=m
    return F(lo,_grid)
def interval(k,n,a):return lower(k,n,a),1-lower(n-k,n,a)
def solve(cfg):
    if not isinstance(cfg,dict) or set(cfg)!={'confidence','shots'}:
        raise ValueError('expected confidence and shots')
    c=inv['prob'](cfg['confidence']); shots=cfg['shots']
    if not 0<c<1 or not isinstance(shots,dict) or not set(shots)<=set('XYZ'):
        raise ValueError('expected confidence in (0,1) and axis counts')
    bounds={};a=(1-c)/(2*len(shots)) if shots else None
    for k,v in shots.items():
        if not isinstance(v,list) or len(v)!=2 or any(type(i) is not int for i in v) or not 0<=v[0]<=v[1]<=120 or v[1]==0:
            raise ValueError('axis counts must be [successes,shots] with 1–120 shots')
        bounds[k]=list(map(str,interval(*v,a)))
    poly=inv['bounds'](bounds)
    if poly['feasible']:
        i=poly['probabilities']['I']
        poly['average_fidelity']=[str((1+2*F(i[k]['value']))/3) for k in ('minimum','maximum')]
    return dict(confidence=str(c),tail_budget=None if a is None else str(a),axis_intervals=bounds,channel=poly)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(4097)
        if len(raw)>4096:raise ValueError('input exceeds 4096 bytes')
        r=solve(json.loads(raw))
    except (ValueError,OSError,RecursionError) as e:p.exit(2,f'paulishot: {e}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
