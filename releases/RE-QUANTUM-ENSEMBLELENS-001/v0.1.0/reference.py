"""Independent rational Bloch-coordinate classroom oracle."""
from fractions import Fraction as F
def bloch(w):
    return (w[2]-w[3],w[4]-w[5],w[0]-w[1])
def matrix(b):
    x,y,z=b
    return [[[str((1+z)/2),"0"],[str(x/2),str(-y/2)]],[[str(x/2),str(y/2)],[str((1-z)/2),"0"]]]
def purity(b):return (1+sum(x*x for x in b))/2
def delta(a,b):return sum((x-y)**2 for x,y in zip(a,b))/4
