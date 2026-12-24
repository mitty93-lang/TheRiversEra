"""Independent direct Lagrange product evaluation oracle."""
from fractions import Fraction as F
from math import prod
def lagrange(nodes,t):
    return sum((y*prod(((t-u)/(x-u) for j,(u,_) in enumerate(nodes) if i!=j),start=F(1)) for i,(x,y) in enumerate(nodes)),F(0))
