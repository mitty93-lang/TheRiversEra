import json, unittest
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from adaptive_source_precision import solve

def oracle(slots,t,p,groups,erased):
    # Direct fixed-common-code constraints, independent of the production cut sweep.
    def tails(x,z):
        w=[(3+x)/12,(1-x)/4,(1+x)/4,(3-x)/12]
        return sum(wi*min(F(1),max(F(0),i+1-z)) for i,wi in enumerate(w))
    def excess(x):
        return sum(w*(max(F(0),i+1-t)**2-max(F(0),i-t)**2)/2
                   for i,w in enumerate([(3+x)/12,(1-x)/4,(1+x)/4,(3-x)/12]))
    best=F(0)
    H=[]
    for erased in [erased]:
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




class Adaptive(unittest.TestCase):
    def test_independent_erasure_conditioned_policies(self):
        d=json.loads(Path('EXAMPLE.json').read_text())
        G=[[[0,2],[1],[3],[4]],[[0,2],[1,3],[4]],[[0],[1],[2],[3],[4]]]
        for groups,p,r in product(G,['0','1/48','1/64','1/32'],[2,4]):
            D=d|dict(groups=groups,origin=p,ratio=r)
            C=d['costs'];q=F(d['coarse_step']);ts=tuple(map(F,d['probes']))
            elig=[(sum(C[i] for i in A),A) for k in range(6) for A in combinations(range(5),k)]
            A=[]
            for loss in [-1,*range(len(groups))]:
                A.append({mask:oracle(tuple((t,q/r if i in mask else q) for i,t in enumerate(ts)),F(d['target']),F(p),groups,loss)
                          for _,mask in elig})
            front=[];last=None
            for b in sorted({c for c,_ in elig}):
                pre=min(max(w[M] for w in A) for c,M in elig if c<=b)
                post=max(min(w[M] for c,M in elig if c<=b) for w in A)
                if last!=(pre,post):front.append((b,pre,post));last=pre,post
            got=solve(**D)['frontier']
            self.assertEqual([(x['budget'],F(x['prepaid_width']),F(x['adaptive_width'])) for x in got],front)
            for row in got:
                for p0 in row['adaptive_by_erasure']:
                    L=p0['missing_source'];M=tuple(p0['fine_slots'])
                    self.assertEqual(A[L+1][M],F(p0['width']))
                    self.assertLessEqual(sum(C[i] for i in M),row['budget'])
                    if L>=0:self.assertFalse(set(M)&set(groups[L]))
        print('24 matched families; 768 independent full mask evaluations with each possible marked erasure')
    def test_worked(self):
        d=json.loads(Path('EXAMPLE.json').read_text())
        self.assertEqual(solve(**d),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
        goal=F(5,128);z=solve(**d)['frontier']
        self.assertEqual([next(x['budget'] for x in z if F(x[k])<=goal) for k in ('prepaid_width','adaptive_width')],[11,9])
        self.assertEqual(next(x['prepaid_width'] for x in z if x['budget']==9),'1/16')
if __name__=='__main__':unittest.main()
