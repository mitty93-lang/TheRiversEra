from itertools import combinations,permutations
from diagnostic_selective_grace import fixture,instrumented,grace_win
from diagnostic_forward_shortening import shortened
def compare_pairs():
    t,d,h=fixture()
    ref=[o for o in permutations(range(6)) if instrumented(o,t,d,h,informed=True)]
    flag=tuple((i,2) for i in (0,1,2,4))
    out={}
    for j,k in combinations(range(6),2):
        sched=shortened(shortened(t,j),k)
        out[j,k]=tuple(sum(grace_win(o,sched,d,6,mode,()) for o in ref) for mode in ((),flag))
    return out
if __name__=="__main__":print(compare_pairs())
