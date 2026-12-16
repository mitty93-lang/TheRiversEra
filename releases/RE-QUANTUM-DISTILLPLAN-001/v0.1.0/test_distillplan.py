from fractions import Fraction as F
from itertools import product
import unittest
from distillplan import solve
class Independent(unittest.TestCase):
    def test_full_plan_and_batch_oracle(self):
        for p,k,f in product(('1/2','3/4'),(1,2),('1/2','3/4','4/5')):
            a=F(p);q=(1-a)/3;b=[a,q,q,q]
            x=dict(bell=list(map(str,b)),maximum_rounds=2,maximum_raw=12,target_pairs=k,target_identity=f,target_probability='1/2')
            def transform(v,axis):
                h,i,j=((2,1,3),(3,2,1),(1,3,2))[axis];z=[F(0)]*4
                z[0]=v[0]**2+v[h]**2;z[h]=2*v[0]*v[h];z[i]=v[i]**2+v[j]**2;z[j]=2*v[i]*v[j]
                p=sum(z)
                return p,[y/p for y in z]
            def chance(n,ps):
                if not ps:return F(n>=k)
                p=ps[0];r=F(0)
                for bits in product((0,1),repeat=n//2):
                    s=F(1)
                    for bit in bits:s*=p if bit else 1-p
                    r+=s*chance(sum(bits),ps[1:])
                return r
            best=None
            for n in range(1,13):
                out=[]
                for depth in range(3):
                    for path in product(range(3),repeat=depth):
                        v=b;ps=[]
                        for axis in path:
                            y,v=transform(v,axis);ps.append(y)
                        if v[0]>=F(f):
                            r=chance(n,ps)
                            if r>=F(1,2):out.append((depth,-r,path,v[0]))
                if out:best=(n,min(out));break
            r=solve(x);self.assertEqual(r['feasible'],best is not None)
            if best:
                n,(j,p,a,f)=best
                self.assertEqual((r['raw_pairs'],r['rounds'],r['bases'],F(r['conditional_identity']),F(r['batch_success_probability'])),(n,j,a,f,-p))
