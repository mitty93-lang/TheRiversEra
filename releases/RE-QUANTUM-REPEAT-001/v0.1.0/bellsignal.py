"""Exact Bell-diagonal teleportation with noisy classical correction bits."""
import argparse,json,re
from fractions import Fraction as F
from pathlib import Path

def rational(x):
    if type(x) is int and abs(x)<=10**8:return F(x)
    if isinstance(x,str) and re.fullmatch(r'-?[0-9]{1,8}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?',x):return F(x)
    raise ValueError('expected bounded rational numbers')
def dist(x,n):
    if not isinstance(x,list) or len(x)!=n:raise ValueError('invalid probability vector length')
    p=list(map(rational,x))
    if min(p)<0 or sum(p)!=1:raise ValueError('probabilities must be nonnegative with exact sum one')
    return p
def channel(b,c):
    q=[F(sum(b[j]*c[j^i] for j in range(4))) for i in range(4)]
    t=[q[0]+q[i]-sum(q[j] for j in range(1,4) if j!=i) for i in (1,3,2)]
    return q,t
def solve(cfg):
    if not isinstance(cfg,dict) or set(cfg)!={'bell','bit_errors','erasure','states'}:raise ValueError('expected bell, bit_errors, erasure, states')
    b=dist(cfg['bell'],4);c=dist(cfg['bit_errors'],4);e=rational(cfg['erasure'])
    if not 0<=e<=1:raise ValueError('erasure must be between 0 and 1')
    raw=cfg['states']
    if not isinstance(raw,list) or not 1<=len(raw)<=48:raise ValueError('supply 1–48 Bloch states')
    states=[]
    for v in raw:
        if not isinstance(v,list) or len(v)!=3:raise ValueError('expected [x,y,z] Bloch vector')
        v=list(map(rational,v))
        if sum(x*x for x in v)!=1:raise ValueError('Bloch input must be an exact pure-state vector')
        states.append(v)
    def result(b,c):
        q,t=channel(b,c)
        return dict(pauli_probabilities=q,bloch_factors=t,entanglement_fidelity=q[0],
                    average_fidelity=(1+2*q[0])/3,worst_fidelity=(1+min(t))/2,
                    states=[dict(output=[x*y for x,y in zip(t,v)],
                                 fidelity=(1+sum(y*x*x for x,y in zip(v,t)))/2) for v in states])
    return json.loads(json.dumps(dict(ideal=result([1,0,0,0],[1,0,0,0]),
             bell_only=result(b,[1,0,0,0]),classical_only=result([1,0,0,0],[(1-e)*x+e/4 for x in c]),
             combined=result(b,[(1-e)*x+e/4 for x in c]),
             no_reliable_communication=result(b,[F(1,4)]*4)),default=str))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(16385)
        if len(raw)>16384:raise ValueError('input exceeds 16 KiB')
        r=solve(json.loads(raw))
    except (OSError,ValueError,RecursionError) as e:p.exit(2,f'bellsignal: {e}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
