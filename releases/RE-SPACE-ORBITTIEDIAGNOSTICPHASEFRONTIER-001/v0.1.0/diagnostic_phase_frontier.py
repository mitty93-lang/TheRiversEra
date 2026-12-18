from itertools import permutations
from diagnostic_selective_grace import fixture,instrumented,grace_win
from diagnostic_forward_shortening import shortened
def landscape():
    t,d,h=fixture()
    ref=[o for o in permutations(range(6)) if instrumented(o,t,d,h,informed=True)]
    flags=tuple((j,2) for j in (0,1,2,4))
    return {(n,p):frozenset(o for o in ref if grace_win(o,shortened(t,p),
             tuple(n if j==3 else x for j,x in enumerate(d)),6,flags,()))
            for n in (2,1,0) for p in range(6)}
if __name__=="__main__":print({k:len(v) for k,v in landscape().items()})
