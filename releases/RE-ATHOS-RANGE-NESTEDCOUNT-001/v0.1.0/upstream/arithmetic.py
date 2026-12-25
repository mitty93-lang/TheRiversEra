from fractions import Fraction as F
from math import comb
def share(n,i,k):
    return F(comb(i,k),comb(n,k))
