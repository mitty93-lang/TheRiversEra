from itertools import permutations
from diagnostic_selective_grace import fixture,instrumented,grace_win
def compare():
 t,d,h=fixture()
 orders=[o for o in permutations(range(6)) if instrumented(o,t,d,h,informed=True)]
 fast=tuple(0 if j==3 else x for j,x in enumerate(d))
 flags=tuple((j,2) for j in (0,1,2,4))
 return {(age,on):(frozenset(o for o in orders if grace_win(o,t,d,age,flags if on else (), (1,3))),
                  frozenset(o for o in orders if grace_win(o,t,fast,age,flags if on else (), (1,))))
         for age in (5,6,7) for on in (False,True)}
if __name__=="__main__":
 for key,(a,b) in compare().items():print(key,len(a),len(b),len(a&b))
