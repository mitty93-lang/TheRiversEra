from itertools import permutations
from diagnostic_selective_grace import fixture,instrumented,grace_win
def shortened(t,phase):
    return tuple(tuple(max(1,d-1) if j==phase else d for j,d in enumerate(row)) for row in t)
def compare():
    t,d,h=fixture()
    orders=[o for o in permutations(range(6)) if instrumented(o,t,d,h,informed=True)]
    flags=tuple((j,2) for j in (0,1,2,4))
    out={}
    for j in range(6):
        sched=shortened(t,j)
        out[j]=(sum(instrumented(o,sched,(0,)*6,6,informed=True) for o in orders),
          sum(grace_win(o,sched,d,6,flags,()) for o in orders))
    return out
if __name__=="__main__":print(compare())
