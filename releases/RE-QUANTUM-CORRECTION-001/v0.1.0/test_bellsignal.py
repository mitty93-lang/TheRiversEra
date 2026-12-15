import cmath, math, json, unittest
from fractions import Fraction as F
from pathlib import Path
from bellsignal import solve

def pauli(v,k):
    a,b=v
    if k&2:b=-b
    return (b,a) if k&1 else (a,b)
def branch(v,k,measurement):
    # Build the resource from |00>+|11>, apply Alice CNOT/H, then project.
    w=[0j]*8
    for i in range(2):
      for j in range(2):
        resource=pauli((1,0) if j==0 else (0,1),k)
        for m in range(2):
          w[4*i+2*(j^i)+m]+=v[i]*resource[m]/math.sqrt(2)
    off=2*(measurement&1); sign=-1 if measurement&2 else 1
    return [(w[off+i]+sign*w[off+4+i])/math.sqrt(2) for i in range(2)]

class SignalTests(unittest.TestCase):
 def test_circuit_oracle(self):
    states=[[1,0,0],[0,1,0],[0,0,1],[-1,0,0],[0,-1,0],[0,0,-1],['3/5',0,'4/5']]
    n=0
    for b in ([1,0,0,0],['1/2','1/2',0,0],['1/4']*4,['1/2',0,'1/4','1/4']):
     for c in ([1,0,0,0],['1/2',0,0,'1/2'],['1/4']*4,[0,1,0,0]):
      for e in (0,'1/3',1):
       got=solve(dict(bell=b,bit_errors=c,erasure=e,states=states))['combined']
       approx=[]
       for v,out in zip(states,got['states']):
        x,y,z=map(lambda s:float(F(s)),v)
        a=math.sqrt((1+z)/2);v0=(a,(x+1j*y)/(2*a)) if a else (0,1)
        f=0
        for k,m,j in __import__('itertools').product(range(4),repeat=3):
         amp=pauli(branch(v0,k,m),m^j)
         err=(1-F(e))*F(c[j])+F(e)/4
         f+=float(F(b[k])*err)*abs(sum(complex(i).conjugate()*q for i,q in zip(v0,amp)))**2
        self.assertAlmostEqual(float(F(out['fidelity'])),f,places=12)
        approx.append(f);n+=1
       self.assertAlmostEqual(float(F(got['worst_fidelity'])),min(approx[:3]))
       self.assertAlmostEqual(float(F(got['average_fidelity'])),sum(approx[:6])/6)
    self.assertEqual(n,336)
 def test_fixture(self):
    x=json.loads(Path(__file__).with_name('EXAMPLE.json').read_text());r=solve(x)
    self.assertEqual(F(r['no_reliable_communication']['average_fidelity']),F(1,2))
    self.assertEqual(F(r['ideal']['average_fidelity']),1)
    self.assertNotEqual(r['combined']['states'][0]['fidelity'],r['combined']['states'][1]['fidelity'])
 def test_invalid(self):
    with self.assertRaises(ValueError):
     solve(json.loads(Path(__file__).with_name('INVALID.json').read_text()))
