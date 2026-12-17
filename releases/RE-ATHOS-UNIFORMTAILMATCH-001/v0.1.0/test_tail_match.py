import json,sys,subprocess,unittest
from itertools import product
from fractions import Fraction as F
from tail_match import solve

def direct(u,v,p):
    # Four equations, eliminate first four weights in terms of the fifth.
    def w(e):
        b=(5*u-6*p+2*e-v)/4;d=u-b-2*p-2*e
        return [1-p-b,b,p-d-e,d,e]
    a,b=w(F(0)),w(F(1))
    l,h=F(0),F(1)
    for x,y in zip(a,b):
        d=y-x
        if d>0:l=max(l,-x/d)
        elif d<0:h=min(h,-x/d)
        elif x<0:return None
    if l>h:return None
    def ex(z):
        return sum(x*max(F(0),i+F(1,2)-2) for i,x in enumerate(w(z)))
    return sorted((ex(l),ex(h)))

class T(unittest.TestCase):
    def test_oracle(self):
        profiles=[[(i,i+1)] for i in range(5)]
        pairs=set()
        for w in product(range(5),repeat=4):
            e=4-sum(w)
            if e>=0:
                w=(*w,e);u=sum(F(i*x,4) for i,x in enumerate(w));v=sum(F(i*i*x,4) for i,x in enumerate(w));pairs.add((u,v))
        n=0
        for u,v in sorted(pairs):
            for j in range(9):
                p=F(j,8);e=direct(u,v,p)
                z=solve(profiles,u+F(1,2),u+v+F(1,3),2,p)
                self.assertEqual(z["feasible"],e is not None)
                if e is not None:
                    self.assertEqual([F(z[k]["expected_excess"]) for k in ("minimum","maximum")],e)
                    for k,x in zip(("minimum","maximum"),e):
                        w=[(a["profile"],F(a["weight"])) for a in z[k]["mixture"]]
                        self.assertEqual(sum(a for i,a in w),1)
                        self.assertEqual(sum(i*a for i,a in w),u)
                        self.assertEqual(sum(i*i*a for i,a in w),v)
                        self.assertEqual(sum(a for i,a in w if i>=2),p)
                        self.assertEqual(F(z[k]["conditional_excess"]) if p else z[k]["conditional_excess"],x/p if p else None)
                n+=1
        print(f"{n} independent exact frequency-conditioned bands")
    def test_cli(self):
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","tail_match.py","EXAMPLE.json"]))
        self.assertEqual([z[k]["conditional_excess"] for k in ("minimum","maximum")],["43/30","29/18"])
        self.assertEqual([z[k]["expected_excess"] for k in ("minimum","maximum")],["43/50","29/30"])
        self.assertEqual(solve([[(0,1)]],0,0,2,0)["reason"],"infeasible_moments")
if __name__=="__main__":unittest.main()
