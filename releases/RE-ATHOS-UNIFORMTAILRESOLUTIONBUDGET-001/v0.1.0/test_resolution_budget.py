import json, unittest
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from resolution_budget import solve

def oracle(slots,t,p,e):
    # Direct fixed-common-code constraints, independent of the production cut sweep.
    def tails(x,z):
        w=[(3+x)/12,(1-x)/4,(1+x)/4,(3-x)/12]
        return sum(wi*min(F(1),max(F(0),i+1-z)) for i,wi in enumerate(w))
    def excess(x):
        return sum(w*(max(F(0),i+1-t)**2-max(F(0),i-t)**2)/2
                   for i,w in enumerate([(3+x)/12,(1-x)/4,(1+x)/4,(3-x)/12]))
    best=F(0)
    for J in combinations(slots,len(slots)-2*e):
        ab=[(tails(F(0),z),tails(F(1),z)-tails(F(0),z),q) for z,q in J]
        def walk(i,lo,hi,assigned):
            nonlocal best
            if lo>hi:return
            if lo==hi and any((a+b*lo-p)//q!=k for (a,b,q),k in assigned):return
            if i==len(ab):
                best=max(best,abs(excess(hi)-excess(lo)))
                return
            a,b,q=ab[i]
            L,H=sorted((a+b*lo,a+b*hi))
            for k in range((L-p)//q,(H-p)//q+1):
                if b:
                    u,v=sorted(((p+q*k-a)/b,(p+q*(k+1)-a)/b))
                    walk(i+1,max(lo,u),min(hi,v),assigned+[((a,b,q),k)])
                else:
                    walk(i+1,lo,hi,assigned+[((a,b,q),k)])
        walk(0,-F(1),F(1),[])
    return best


class Budget(unittest.TestCase):
    def test_direct_retained_bins(self):
        for ts,q,r,p,e in product([['1/2','1','4/3','3/2','7/4'],['1/2','1','3/2','5/2','3'],['1','1','2','3','3']],['1/8','1/12'],[2,4],['0','1/48'],[0,1]):
            q,p=F(q),F(p)
            R=solve(ts,'3/2',q,r,p,e)['frontier']
            for k,row in enumerate(R):
                v=[(oracle(tuple((F(x),q/r if i in A else q) for i,x in enumerate(ts)),F(3,2),p,e),list(A))
                   for A in combinations(range(len(ts)),k)]
                best=min(a for a,_ in v)
                self.assertEqual(row['best_width'],str(best))
                self.assertEqual(row['optimal_slots'],[A for a,A in v if a==best])
            self.assertEqual([F(x['best_width']) for x in R],sorted([F(x['best_width']) for x in R],reverse=True))
        print('48 source families; 288 independent budget frontiers; 1536 full mask oracles')
    def test_worked_and_validation(self):
        d=json.loads(Path('EXAMPLE.json').read_text())
        z=solve(**d)
        self.assertEqual(z,json.loads(Path('EXAMPLE-RESULT.json').read_text()))
        S=z['frontier']
        self.assertEqual([S[i]['best_width'] for i in (0,1,2,5)],['5/96','5/96','5/128','5/128'])
        self.assertEqual(S[2]['slope_greedy_width'],'5/96')
        with self.assertRaises(ValueError):solve(**(d|dict(ratio=1)))
if __name__=='__main__':unittest.main()
