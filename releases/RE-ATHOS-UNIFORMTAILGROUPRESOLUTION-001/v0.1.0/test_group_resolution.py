import json, unittest
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from group_resolution import solve

def oracle(slots,t,p,groups):
    # Direct fixed-common-code constraints, independent of the production cut sweep.
    def tails(x,z):
        w=[(3+x)/12,(1-x)/4,(1+x)/4,(3-x)/12]
        return sum(wi*min(F(1),max(F(0),i+1-z)) for i,wi in enumerate(w))
    def excess(x):
        return sum(w*(max(F(0),i+1-t)**2-max(F(0),i-t)**2)/2
                   for i,w in enumerate([(3+x)/12,(1-x)/4,(1+x)/4,(3-x)/12]))
    best=F(0)
    H=[tuple(slots[i] for i in range(len(slots)) if i not in set(A) and i not in set(B))
       for A,B in product([[]]+groups,repeat=2)]
    for J in {tuple(sorted(j)) for j in H}:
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



class Groups(unittest.TestCase):
    def test_direct_receiver_feasibility(self):
        G=([list([i]) for i in range(5)],[[0,1],[2],[3],[4]],[[0,1],[1,2],[3,4]])
        for ts,q,r,p,groups in product([['1/2','1','4/3','3/2','7/4'],['1/2','1','3/2','5/2','3']],['1/8','1/12'],[2,4],['0','1/48'],G):
            Q,P=F(q),F(p); C=[3,2,1,4,2]
            got=solve(ts,'3/2',q,r,p,C,groups)['frontier']; minima=[]
            for k in range(6):
                for A in combinations(range(5),k):
                    w=oracle(tuple((F(x),Q/r if i in A else Q) for i,x in enumerate(ts)),F(3,2),P,groups)
                    minima.append((sum(C[i] for i in A),w,list(A)))
            expected=[];best=None
            for c in sorted({a for a,_,_ in minima}):
                w=min(w for a,w,_ in minima if a<=c)
                if best is None or w<best:
                    expected.append(dict(budget=c,width=str(w),cheapest_masks=sorted((A for a,v,A in minima if a==c and w==v),key=lambda x:sum(1<<i for i in x))));best=w
            self.assertEqual(got,expected)
        print('48 matched measurement-group/pricing families, 1536 independently enumerated allocations')
    def test_worked(self):
        d=json.loads(Path('EXAMPLE.json').read_text())
        self.assertEqual(solve(**d),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
        a=solve(**d)['frontier']
        b=solve(**(d|dict(groups=[[i] for i in range(5)])))['frontier']
        target=F(5,128)
        self.assertEqual(next(x['budget'] for x in a if F(x['width'])<=target),8)
        self.assertEqual(next(x['budget'] for x in b if F(x['width'])<=target),5)
        self.assertEqual([a[-1]['width'],b[-1]['width']],['5/128','5/192'])
if __name__=='__main__':unittest.main()
