"""Exact verification of a generic unit-mass harmonic oscillator."""
from fractions import Fraction as Q
def potential(x,k):return k*x*x/2
def force(x,k):return -k*x
def step(x,v,k,h):
    w=v+h*force(x,k)/2
    y=x+h*w
    return y,w+h*force(y,k)/2
def energy(x,v,k): return v*v/2+potential(x,k)
def verify(x=Q(3,7),v=Q(-2,5),k=Q(5,3),h=Q(1,20)):
    if k<=0 or h<=0 or k*h*h>=4: raise ValueError('require positive k and step, and k times step squared below 4')
    eps=Q(1,73)
    assert (potential(x+eps,k)-potential(x-eps,k))/(2*eps)==-force(x,k)
    y,w=step(x,v,k,h)
    assert step(y,w,k,-h)==(x,v)
    # The exact discrete invariant is not continuous physical energy.
    effective=k*(1-k*h*h/4)
    invariant=lambda a,b:(b*b+effective*a*a)/2
    assert invariant(y,w)==invariant(x,v)
    return dict(gradient_matches=True,reversal_exact=True,discrete_invariant_exact=True,ordinary_energy_delta=str(energy(y,w,k)-energy(x,v,k)))
def main():
    import argparse,json,sys
    p=argparse.ArgumentParser()
    p.add_argument('--x',default='3/7');p.add_argument('--v',default='-2/5')
    p.add_argument('--k',default='5/3');p.add_argument('--step',default='1/20')
    a=p.parse_args()
    try:print(json.dumps(verify(*map(Q,(a.x,a.v,a.k,a.step))),indent=2))
    except (ValueError,ArithmeticError) as e:print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
