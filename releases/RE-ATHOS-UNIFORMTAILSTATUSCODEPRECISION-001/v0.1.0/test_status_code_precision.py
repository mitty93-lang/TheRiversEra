import json, unittest
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from status_code_precision import solve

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






def relation(d,budget):
    t=tuple(map(F,d['probes']));q=F(d['coarse_step']);p=F(d['origin']);r=d['ratio'];G=d['groups']
    masks=[x for k in range(len(t)+1) for x in combinations(range(len(t)),k) if sum(d['costs'][j] for j in x)<=budget]
    cover=[sum(1<<i for i,e in enumerate(range(-1,len(G))) if oracle(tuple((x,q/r if j in M else q) for j,x in enumerate(t)),F(d['target']),p,G,e)<=F(d['width_target'])) for M in masks]
    return {u for u in range(1<<(len(G)+1)) if any(not u&~c for c in cover)},masks

def direct_code(bits,rel,S):
    if not all(1<<j in rel for j in range(S)):return False
    # Direct rows pinned to zero by XOR; no column equivalence used.
    B=[[a]+[a^(1<<i) for i in range(bits)] for a in range(1<<bits)]
    global_states=(1<<S)-1
    if global_states in rel:return True
    incompatible={(i,j) for i in range(S) for j in range(i+1,S) if (1<<i)|(1<<j) not in rel}
    for T in product(range(1<<bits),repeat=S-1):
        C=(0,*T)
        if any((C[i]^C[j]).bit_count()<3 for i,j in incompatible):continue
        H={}
        for s,a in enumerate(C):
            for b in B[a]:H[b]=H.get(b,0)|(1<<s)
        if all(k in rel for k in H.values()):return True
    return False

class Status(unittest.TestCase):
    def test_independent_receiver_and_uncanonicalized_codes(self):
        d=json.loads(Path('EXAMPLE.json').read_text());S=len(d['groups'])+1
        out=solve(**d)
        for row in out['results']:
            B=row['budget'];rel,_=relation(d,B)
            self.assertEqual([z['feasible'] for z in row['bit_frontier'][:5]],
                             [direct_code(b,rel,S) for b in range(5)])
            for z in row['bit_frontier']:
                if not z['feasible']:continue
                b=z['bits'];W=z['witness'];A={x['word']:x['precision_slots'] for x in W['received_actions']}
                self.assertEqual(W['code_by_status'][0],0)
                for j,c in enumerate(W['code_by_status']):
                    for w in [c]+[c^(1<<i) for i in range(b)]:
                        M=A[w];self.assertLessEqual(sum(d['costs'][i] for i in M),B)
                        q=F(d['coarse_step']);p=F(d['origin'])
                        width=oracle(tuple((F(x),q/d['ratio'] if i in M else q) for i,x in enumerate(d['probes'])),F(d['target']),p,d['groups'],j-1)
                        self.assertLessEqual(width,F(d['width_target']))
        print('20 exact independent budget/bit decisions and all delivered witnesses')
    def test_worked(self):
        d=json.loads(Path('EXAMPLE.json').read_text());o=solve(**d)
        self.assertEqual(o,json.loads(Path('EXAMPLE-RESULT.json').read_text()))
        self.assertEqual([next((x['bits'] for x in a['bit_frontier'] if x['feasible']),None) for a in o['results']],[None,5,5,0])
if __name__=='__main__':unittest.main()
