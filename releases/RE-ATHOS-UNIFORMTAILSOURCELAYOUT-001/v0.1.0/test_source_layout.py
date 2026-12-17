import json, unittest
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from source_layout import solve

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




class Layout(unittest.TestCase):
    def test_independent_joint_price_against_complete_receiver_oracle(self):
        d=json.loads(Path('EXAMPLE.json').read_text())
        for p,r,c in product(['0','1/48','1/64'],[2,4],[[3,2,1,4,2],[1,1,4,2,3]]):
            D=d|dict(origin=p,ratio=r,costs=c);rows=[];n=len(d['probes']);Q=F(d['coarse_step'])
            for key,activation,G in D['layouts']:
                for k in range(n+1):
                    for I in combinations(range(n),k):
                        w=oracle(tuple((F(x),Q/r if i in I else Q) for i,x in enumerate(D['probes'])),F(D['target']),F(p),G)
                        rows.append((activation+sum(c[i] for i in I),w,key,I))
            budgets=sorted({b for b,*_ in rows})
            A=[];best=None
            for b in budgets:
                W=min(w for a,w,*_ in rows if a<=b)
                if best is None or W<best:
                    rec={}
                    for a,w,key,I in rows:
                        if a==b and w==W:rec.setdefault(key,[]).append(list(I))
                    A.append(dict(budget=b,width=str(W),choices=[dict(layout=key,fine_masks=sorted(v,key=lambda I:sum(1<<i for i in I))) for key,v in sorted(rec.items())]))
                    best=W
            self.assertEqual(solve(**D)['frontier'],A)
        print('12 matched calibration/pricing families, 1536 exact complete layout/precision decisions')
    def test_worked(self):
        d=json.loads(Path('EXAMPLE.json').read_text());z=solve(**d)
        self.assertEqual(z,json.loads(Path('EXAMPLE-RESULT.json').read_text()))
        self.assertEqual(z['per_layout'][0]['frontier'],[dict(budget=0,width='5/48',cheapest_masks=[[]])])
        self.assertEqual(next(x['budget'] for x in z['frontier'] if F(x['width'])<=F(5,128)),7)
        self.assertEqual(z['frontier'][-1]['width'],'5/192')
if __name__=='__main__':unittest.main()
