import json, unittest
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from drop_source_precision import solve

def oracle(slots,t,p,groups,losses):
    # Direct fixed-common-code constraints, independent of the production cut sweep.
    def tails(x,z):
        w=[(3+x)/12,(1-x)/4,(1+x)/4,(3-x)/12]
        return sum(wi*min(F(1),max(F(0),i+1-z)) for i,wi in enumerate(w))
    def excess(x):
        return sum(w*(max(F(0),i+1-t)**2-max(F(0),i-t)**2)/2
                   for i,w in enumerate([(3+x)/12,(1-x)/4,(1+x)/4,(3-x)/12]))
    best=F(0)
    H=[]
    for erased in [-1]+(list(range(len(groups))) if losses else []):
        fault=[[]]+[g for j,g in enumerate(groups) if j!=erased]
        lost=[] if erased<0 else groups[erased]
        for left,right in product(fault,repeat=2):
            never_changed=set(range(len(slots)))-set(left)-set(right)-set(lost)
            H.append(tuple(slots[i] for i in never_changed))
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
        G=([list([i]) for i in range(5)],[[0,2],[1],[3],[4]],[[0,2],[1,3],[4]])
        for ts,q,r,p,groups,L in product([['1/2','1','4/3','3/2','7/4'],['1/2','1','3/2','5/2','3']],['1/8','1/12'],[4],['0','1/48'],G,[0,1]):
            Q,P=F(q),F(p); C=[3,2,1,4,2]
            got=solve(ts,'3/2',q,r,p,C,groups,L)['frontier']; minima=[]
            for k in range(6):
                for A in combinations(range(5),k):
                    w=oracle(tuple((F(x),Q/r if i in A else Q) for i,x in enumerate(ts)),F(3,2),P,groups,L)
                    minima.append((sum(C[i] for i in A),w,list(A)))
            expected=[];best=None
            for c in sorted({a for a,_,_ in minima}):
                w=min(w for a,w,_ in minima if a<=c)
                if best is None or w<best:
                    expected.append(dict(budget=c,width=str(w),cheapest_masks=sorted((A for a,v,A in minima if a==c and w==v),key=lambda x:sum(1<<i for i in x))));best=w
            self.assertEqual(got,expected)
        print('48 independent mixed source-loss families, 1536 independently enumerated allocations')
    def test_worked(self):
        d=json.loads(Path('EXAMPLE.json').read_text())
        self.assertEqual(solve(**d),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
        rows=[solve(**(d|v))['frontier'] for v in [{},{'losses':0},{'groups':[[0,2],[1,3],[4]],'losses':1}]]
        target=F(5,128)
        self.assertEqual([next(x['budget'] for x in z if F(x['width'])<=target) for z in rows[:2]],[11,5])
        self.assertEqual(rows[2],[dict(budget=0,width='5/48',cheapest_masks=[[]])])
if __name__=='__main__':unittest.main()
