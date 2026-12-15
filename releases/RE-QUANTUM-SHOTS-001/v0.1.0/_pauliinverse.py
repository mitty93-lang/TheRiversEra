"""Exact inverse simplex bounds from interval-valued Pauli-axis fidelities."""
import argparse,json,re
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

def prob(x):
    if type(x) is int and 0<=x<=1:return F(x)
    if isinstance(x,str) and re.fullmatch(r'[0-9]{1,6}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?',x):
        q=F(x)
        if 0<=q<=1:return q
    raise ValueError('expected bounded rational probability')

def unique(a):
    m=[list(map(F,row)) for row in a]
    for i in range(3):
        p=next((j for j in range(i,3) if m[j][i]),None)
        if p is None:return None
        m[i],m[p]=m[p],m[i]
        c=m[i][i];m[i]=[x/c for x in m[i]]
        for j in range(3):
            if j!=i:
                c=m[j][i];m[j]=[x-c*y for x,y in zip(m[j],m[i])]
    return tuple(row[-1] for row in m)

def pauli(v):
    x,y,z=v
    return ((x+y+z-1)/2,(1+x-y-z)/2,(1-x+y-z)/2,(1-x-y+z)/2)

def bounds(cfg):
    if not isinstance(cfg,dict) or not set(cfg)<=set('XYZ'):
        raise ValueError('expected a dictionary of X, Y, Z intervals')
    planes=[(-1,-1,-1,-1),(-1,1,1,1),(1,-1,1,1),(1,1,-1,1)]
    for i,axis in enumerate('XYZ'):
        if axis not in cfg:continue
        pair=cfg[axis]
        if not isinstance(pair,list) or len(pair)!=2:raise ValueError('expected [lower,upper]')
        lo,hi=map(prob,pair)
        if lo>hi:raise ValueError('lower limit exceeds upper')
        e=[int(j==i) for j in range(3)]
        planes.extend([(*e,hi),(*[-v for v in e],-lo)])
    valid={}
    for trio in combinations(planes,3):
        v=unique(trio)
        if v is not None and all(sum(x*y for x,y in zip(row,v))<=row[-1] for row in planes):
            valid[v]=pauli(v)
    if not valid:return dict(feasible=False,reason='empty Pauli simplex intersection')
    def endpoint(i,choose):
        v=choose(sorted(valid),key=lambda v:valid[v][i])
        return dict(value=str(valid[v][i]),axis=list(map(str,v)),pauli=list(map(str,valid[v])))
    return dict(feasible=True,vertex_count=len(valid),probabilities={
        tag:dict(minimum=endpoint(i,min),maximum=endpoint(i,max)) for i,tag in enumerate('IXYZ')})

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(4097)
        if len(raw)>4096:raise ValueError('input exceeds 4096 bytes')
        r=bounds(json.loads(raw))
    except (ValueError,OSError,RecursionError) as e:p.exit(2,f'pauliinverse: {e}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
