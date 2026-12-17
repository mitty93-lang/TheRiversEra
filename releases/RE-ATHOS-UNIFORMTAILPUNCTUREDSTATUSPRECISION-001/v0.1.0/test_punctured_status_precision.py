import json, unittest
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from punctured_status_precision import solve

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







class Punctured(unittest.TestCase):
    def test_independent_punctured_sphere_certificate(self):
        d=json.loads(Path('EXAMPLE.json').read_text());G=d['groups'];S=[-1,*range(len(G))]
        ts=tuple(map(F,d['probes']));q=F(d['coarse_step']);p=F(d['origin']);r=d['ratio'];T=F(d['target']);goal=F(d['width_target'])
        M=[x for k in range(len(ts)+1) for x in combinations(range(len(ts)),k)]
        W={m:[oracle(tuple((t,q/r if i in m else q) for i,t in enumerate(ts)),T,p,G,s) for s in S] for m in M}
        C={m:sum(d['costs'][i] for i in m) for m in M}
        z=solve(**d)
        reference=solve(**(d|dict(erasures=0,max_bits=5)))
        self.assertEqual([next((b['bits'] for b in x['bit_frontier'] if b['feasible']),None) for x in reference['results']],[None,5,5,0])
        for row in z['results']:
            price=row['budget']
            A={m:{j for j,v in enumerate(V) if v<=goal} for m,V in W.items() if C[m]<=price}
            if price==8:
                self.assertLess(len(set().union(*A.values())),len(S));continue
            if price==11:
                self.assertIn(set(range(len(S))),A.values());continue
            self.assertTrue(all(not any({i,j}<=s for s in A.values()) for i,j in combinations(range(1,len(S)),2)))
            self.assertTrue(all(4*k>2**(k-1) for k in range(1,6)))
            codes=[0,0,0b111100,0b110011,0b001111]
            witness=row['bit_frontier'][-1]['witness']
            found={(x['erased_position'],x['word']):tuple(x['precision_slots']) for x in witness['received_actions']}
            for label,code in [('explicit',codes),('emitted',witness['code_by_status'])]:
                covered=0
                for e in range(-1,6):
                    common=[b for b in range(6) if b!=e]
                    for w in range(64):
                        if e>=0 and w&(1<<e):continue
                        live={i for i,x in enumerate(code) if sum((x^w)>>k&1 for k in common)<=1}
                        if not live:continue
                        covered+=1
                        self.assertTrue(any(live<=s for s in A.values()))
                        if label=='emitted':self.assertLessEqual(live,A[found[(e,w)]])
                self.assertGreaterEqual(covered,1)
                if label=='explicit':self.assertEqual(covered,172)
        self.assertEqual([next((b['bits'] for b in x['bit_frontier'] if b['feasible']),None) for x in z['results']],[None,6,6,0])
        print('160 independently located mask/status widths, 2 coding bounds and at least 344 explicit received words')
    def test_worked(self):
        d=json.loads(Path('EXAMPLE.json').read_text())
        self.assertEqual(solve(**d),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
if __name__=='__main__':unittest.main()
