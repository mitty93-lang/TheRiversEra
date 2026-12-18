from fractions import Fraction as F
from itertools import combinations, permutations, product
from functools import cache
import unittest
@cache
def shapes(n):
    if n==1:return (("",),)
    return tuple(tuple("0"+x for x in a)+tuple("1"+x for x in b)
                 for k in range(1,n) for a in shapes(k) for b in shapes(n-k))
@cache
def labeled(n):
    found=set()
    for per in permutations(range(n)):
        for flags in product((0,1),repeat=n-1):
            edges=(0,)+tuple(i+1 for i,b in enumerate(flags) if b)+(n,)
            groups=[per[i:j] for i,j in zip(edges,edges[1:])]
            for ts in shapes(len(groups)):
                found.add(tuple(dict((i,t) for group,t in zip(groups,ts) for i in group)[i] for i in range(n)))
    return found
