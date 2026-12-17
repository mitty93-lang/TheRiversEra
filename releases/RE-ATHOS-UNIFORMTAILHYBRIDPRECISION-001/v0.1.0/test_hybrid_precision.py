import json, unittest
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from hybrid_precision import solve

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





class Hybrid(unittest.TestCase):
    def test_independent_emitted_threshold_costs(self):
        d=json.loads(Path('EXAMPLE.json').read_text()); q=F(d['coarse_step']);ts=tuple(map(F,d['probes']))
        G=d['groups'];n=len(ts);masks=[frozenset(A) for k in range(n+1) for A in combinations(range(n),k)]
        E=[set()]+[set(g) for g in G]
        base=([1,2,3,4,5],[5,4,3,2,1],[3,2,1,4,2])
        studies=0
        for p,r in product(['0','1/48','1/64'],[2,4]):
            W=[{A:oracle(tuple((t,q/r if j in A else q) for j,t in enumerate(ts)),F(d['target']),F(p),G,i-1)
                for A in masks} for i in range(len(E))]
            for c,l in [(base[0],base[1]),(base[2],[v+1 for v in base[2]])]:
                res=solve(**(d|dict(origin=p,ratio=r,early_cost=c,late_cost=l)))['targets'];studies+=1
                for y in res:
                    g=F(y['target_width'])
                    possible=[{A for A in masks if w[A]<=g} for w in W]
                    # Directly filter complete survivor sets accepted by each transcript class.
                    fixed=min((sum(c[x] for x in A) for A in set.intersection(*possible)),default=None)
                    packages={}
                    for A in masks:
                        costs=[]
                        for F0,P in zip(E,possible):
                            paid={sum(l[x] for x in B-A) for B in P if B>=A and not (B-A)&F0}
                            if not paid:break
                            costs.append(min(paid))
                        if len(costs)==len(E):packages[A]=sum(c[x] for x in A)+max(costs)
                    best=min(packages.values(),default=None)
                    M=y['best_policy']
                    self.assertEqual((y['prepaid_budget'],y['pure_recourse_budget'],M['guaranteed_budget'] if M else None),(fixed,packages.get(frozenset()),best))
                    if M:
                        A=frozenset(M['early_slots'])
                        for row,F0,w in zip(M['recourse'],E,W):
                            B=frozenset(row['additional_slots'])
                            self.assertFalse(B&(A|F0));self.assertEqual(w[A|B],F(row['width']))
                            self.assertLessEqual(w[A|B],g)
        print(f'{studies} independently verified geometry/price menus; {studies*len(d["width_targets"])} threshold comparisons')
    def test_worked(self):
        d=json.loads(Path('EXAMPLE.json').read_text())
        self.assertEqual(solve(**d),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
        self.assertTrue(any(y['best_policy'] and y['best_policy']['guaranteed_budget']<min(y['prepaid_budget'],y['pure_recourse_budget']) for y in solve(**d)['targets']))
if __name__=='__main__':unittest.main()
