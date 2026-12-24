import unittest,math
from fractions import Fraction as F
from itertools import product
from receiver_contraction import solve
def matmul(a,b):return [[sum(a[i][k]*b[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
def dagger(a):return [[a[j][i].conjugate() for j in range(2)] for i in range(2)]
def rho(v):
 x,y,z=map(float,v);return [[(1+z)/2,complex(x,-y)/2],[complex(x,y)/2,(1-z)/2]]
def channel(s,g,q):
 c=math.sqrt(1-g);h=math.sqrt(g);p=math.sqrt(q);r=math.sqrt(1-q)
 K=[[[p,0],[0,p*c]],[[0,p*h],[0,0]],[[r*c,0],[0,r]],[[0,0],[r*h,0]]]
 terms=[matmul(matmul(k,s),dagger(k)) for k in K]
 return [[sum(t[i][j] for t in terms) for j in range(2)] for i in range(2)]
def distance_sq(a,b):
 m=[[a[i][j]-b[i][j] for j in range(2)] for i in range(2)]
 # Trace-zero Hermitian 2x2 difference, eigenvalues +/-sqrt(-det).
 return -(m[0][0]*m[1][1]-m[0][1]*m[1][0]).real
class Tests(unittest.TestCase):
 def test_independent_kraus(self):
    states=[tuple(F(x,2) for x in v) for v in product((-1,0,1),repeat=3) if sum(x*x for x in v)<=4]
    states += [(F(1),F(0),F(0)),(F(-1),F(0),F(0)),(F(0),F(0),F(1)),(F(0),F(0),F(-1))]
    cases=0
    for a,b,g,q in product(states,states,(F(0),F(1,4),F(3,4),F(1)),(F(0),F(2,5),F(1))):
        res=solve({"state_a":list(map(str,a)),"state_b":list(map(str,b)),"gamma":str(g),"ground_weight":str(q)})
        self.assertAlmostEqual(float(F(res["input_trace_distance_squared"])),distance_sq(rho(a),rho(b)),places=12)
        aa,bb=channel(rho(a),float(g),float(q)),channel(rho(b),float(g),float(q))
        self.assertAlmostEqual(float(F(res["output_trace_distance_squared"])),distance_sq(aa,bb),places=12)
        cases+=1
    print("Independent Kraus density matrix cases:",cases)
 def test_invalid(self):
    for a,g in ((["2","0","0"],"1/4"),(["0","0","0"],"3/2")):
        with self.assertRaises(ValueError):solve({"state_a":a,"state_b":[0,0,0],"gamma":g,"ground_weight":1})
if __name__=="__main__":unittest.main()
