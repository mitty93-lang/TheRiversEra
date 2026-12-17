"""Exact worst-case identification width for a calibrated, quantized mixture."""
from fractions import Fraction as F
from itertools import product
import json, sys

S=(1,-3,3,-1)

def coefficient(t, kind):
    vals=[]
    for i in range(4):
        l,h=max(F(i),t),F(i+1)
        vals.append(F(0) if l>=h else h-l if kind=='tail' else ((h-t)**2-(l-t)**2)/2)
    return sum(vals)/4, sum(a*v for a,v in zip(S,vals))/12

def width(probes, step, phase, errors):
    lines=[coefficient(t,'tail') for t in probes]
    def word(x):
        return tuple((a+b*x-phase)//step for a,b in lines)
    cuts={-F(1),F(1)}
    for a,b in lines:
        if not b:continue
        lo,hi=(a-abs(b)-phase)//step,(a+abs(b)-phase)//step
        for k in range(lo,hi+1):
            x=(phase+k*step-a)/b
            if -1<x<1:cuts.add(x)
    cuts=sorted(cuts)
    spans=[(word(x),x,x) for x in cuts]
    spans += [(word((x+y)/2),x,y) for x,y in zip(cuts,cuts[1:])]
    delta, left,right=max((y-x,x,y) for (p,x,_),(q,_,y) in product(spans,repeat=2)
                         if sum(a!=b for a,b in zip(p,q))<=2*errors)
    return delta,left,right

def solve(probes,target,step,phases,errors):
    probes=tuple(map(F,probes));target=F(target);step=F(step);phases=sorted(set(map(F,phases)))
    if not 2<=len(probes)<=7 or not F(1,100)<=step<=1 or not 1<=len(phases)<=16 or any(not 0<=p<step for p in phases) or type(errors) is not int or errors not in [0,1]:raise ValueError('invalid dimensions, resolution, grid origin, or error count')
    gain=abs(coefficient(target,'excess')[1])
    vals=[]
    for p in phases:
        d,a,b=width(probes,step,p,errors)
        vals.append(dict(phase=str(p),parameter_width=str(d),excess_width=str(d*gain),limiting_parameter_endpoints=[str(a),str(b)]))
    best=min(F(v['excess_width']) for v in vals)
    return dict(target_slope_magnitude=str(gain),best_excess_width=str(best),best_phases=[v['phase'] for v in vals if F(v['excess_width'])==best],candidates=vals)

if __name__=='__main__':
    try:
        with open(sys.argv[1],'rb') as f:d=json.loads(f.read(16385))
        if set(d)!={'probes','target','step','phases','errors'}:raise ValueError('unexpected fields')
        print(json.dumps(solve(**d),indent=2,sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
