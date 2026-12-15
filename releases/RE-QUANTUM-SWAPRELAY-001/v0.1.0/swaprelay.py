"""Compare simultaneous-pair entanglement swapping with a direct reference."""
from fractions import Fraction as F
import sys,json

def solve(c):
    if not isinstance(c,dict) or set(c)!={'first','second','readout','direct','heralds'}:raise ValueError('invalid configuration keys')
    def dist(k,n,unit=True):
        v=c[k]
        if not isinstance(v,list) or len(v)!=n or any(type(x) not in (int,str) or len(str(x))>24 for x in v):raise ValueError('expected bounded exact rational vector')
        w=list(map(F,v))
        if min(w)<0 or max(w)>1 or unit and sum(w)!=1:raise ValueError('invalid probabilities')
        return w
    a,b,e,d=[dist(k,4) for k in ['first','second','readout','direct']]
    p,q,r,j=dist('heralds',4,False)
    swap=[sum(a[x]*b[y]*e[t^x^y] for x in range(4) for y in range(4)) for t in range(4)]
    def result(v,h):
        return dict(bell_weights=list(map(str,v)),success_probability=str(h),conditional_teleportation_fidelity=str((1+2*v[0])/3) if h else None,ideal_bell_weight_per_trial=str(h*v[0]))
    return dict(swap=result(swap,p*q*r),direct=result(d,j))
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('supply a JSON input')
        with open(sys.argv[1],'rb') as f:raw=f.read(8193)
        if len(raw)>8192:raise ValueError('input exceeds 8 KiB')
        print(json.dumps(solve(json.loads(raw)),indent=2))
    except (ValueError,TypeError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
