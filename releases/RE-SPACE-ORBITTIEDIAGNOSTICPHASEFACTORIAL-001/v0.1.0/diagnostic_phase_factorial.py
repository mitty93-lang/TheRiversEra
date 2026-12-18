from itertools import permutations
from diagnostic_selective_grace import fixture,instrumented,grace_win
from diagnostic_forward_shortening import shortened

def factorial():
    t,d,h=fixture()
    ref=[o for o in permutations(range(6)) if instrumented(o,t,d,h,informed=True)]
    flags=tuple((j,2) for j in (0,1,2,4))
    out={}
    for phase in (2,3):
        sched=shortened(t,phase)
        for instant in (False,True):
            service=(0,)*6 if instant else d
            out[phase,instant]=(sum(grace_win(o,sched,service,6,(),()) for o in ref),
                sum(grace_win(o,sched,service,6,flags,()) for o in ref),
                sum(instrumented(o,sched,service,6,informed=True) for o in ref))
    return out
if __name__=="__main__":print(factorial())
