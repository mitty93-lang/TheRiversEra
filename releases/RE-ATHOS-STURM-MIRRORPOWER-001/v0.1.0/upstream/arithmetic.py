from fractions import Fraction as F
def evalp(p,x):
    y=F(0)
    for a in reversed(p):y=y*x+a
    return y
