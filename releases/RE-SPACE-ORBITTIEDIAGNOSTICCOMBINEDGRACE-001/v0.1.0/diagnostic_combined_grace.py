from itertools import permutations,product
from diagnostic_selective_grace import fixture,instrumented,grace_win
def table():
 t,d,h=fixture()
 orders=[o for o in permutations(range(6)) if instrumented(o,t,d,h,informed=True)]
 flags=tuple((j,2) for j in (0,1,2,4))
 return {(g,s):sum(grace_win(o,t,tuple(0 if i==s else x for i,x in enumerate(d)),6,flags,(g,)) for o in orders) for g,s in product(range(6),(0,2,3,4))}
