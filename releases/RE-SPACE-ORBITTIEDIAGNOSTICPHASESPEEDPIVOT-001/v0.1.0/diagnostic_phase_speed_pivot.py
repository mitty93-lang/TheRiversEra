from itertools import permutations
from diagnostic_selective_grace import fixture,instrumented,grace_win
from diagnostic_forward_shortening import shortened
def compare():
    t,d,h=fixture()
    ref=[o for o in permutations(range(6)) if instrumented(o,t,d,h,informed=True)]
    flags=tuple((j,2) for j in (0,1,2,4))
    result={}
    for j,new in ((None,None),*((j,n) for j in (0,2,3,4) for n in (1,0))):
        service=tuple(new if i==j else x for i,x in enumerate(d))
        result[j,new]=tuple(sum(grace_win(o,shortened(t,phase),service,6,flags,()) for o in ref) for phase in (2,3))
    return result
if __name__=="__main__":print(compare())
