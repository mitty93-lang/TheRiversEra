import json, unittest
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from availability_labels import solve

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





def partitions(seq):
    if not seq:
        yield ()
        return
    a,*tail=seq
    for p in partitions(tail):
        yield (frozenset([a]),)+p
        for j,g in enumerate(p):
            yield p[:j]+(g|{a},)+p[j+1:]

class Labels(unittest.TestCase):
    def test_independent_partition_minima(self):
        d=json.loads(Path('EXAMPLE.json').read_text());ts=tuple(map(F,d['probes']));q=F(d['coarse_step']);G=d['groups'];n=len(ts)
        P=list(partitions(list(range(len(G)+1))))
        M=[frozenset(a) for k in range(n+1) for a in combinations(range(n),k)]
        for p,r in product(['0','1/48','1/64'],[2,4]):
            pp=F(p)
            widths=[{m:oracle(tuple((t,q/r if j in m else q) for j,t in enumerate(ts)),F(d['target']),pp,G,e)
                     for m in M} for e in range(-1,len(G))]
            for late in (d['late_cost'],[1,3,7,3,2]):
                z=solve(**(d|dict(origin=p,ratio=r,late_cost=late)))['targets']
                for row in z:
                    g=F(row['target_width'])
                    expected=[None]*(len(G)+1)
                    for A in M:
                        charged=sum(d['early_cost'][i] for i in A)
                        Q={E:min((sum(late[i] for i in B) for B in M if not B&A and all(widths[j][A|B]<=g for j in E)),default=None)
                           for E in {E for partition in P for E in partition}}
                        for P0 in P:
                            C=[Q[E] for E in P0]
                            if None in C:continue
                            w=charged+max(C)
                            for j in range(len(P0)-1,len(expected)):
                                if expected[j] is None or w<expected[j]:expected[j]=w
                    self.assertEqual([x['policy']['worst_budget'] if x['policy'] else None for x in row['label_frontier']],expected)
                    for x in row['label_frontier']:
                        Y=x['policy']
                        if Y is None:continue
                        A=frozenset(Y['early_slots'])
                        self.assertLessEqual(len(Y['labels']),x['max_labels'])
                        self.assertEqual(sorted(j for E in Y['labels'] for j in E['erasure_indices']),list(range(-1,len(G))))
                        for E in Y['labels']:
                            B=frozenset(E['late_slots'])
                            self.assertTrue(all(widths[j+1][A|B]<=g for j in E['erasure_indices']))
        print('12 independent menus, 48 width targets, 240 labelled budget values; explicit set partitions')
    def test_worked(self):
        d=json.loads(Path('EXAMPLE.json').read_text());z=solve(**d)
        self.assertEqual(z,json.loads(Path('EXAMPLE-RESULT.json').read_text()))
        self.assertEqual([x['policy']['worst_budget'] for x in z['targets'][0]['label_frontier']],[11,11,11,9,9])
if __name__=='__main__':unittest.main()
