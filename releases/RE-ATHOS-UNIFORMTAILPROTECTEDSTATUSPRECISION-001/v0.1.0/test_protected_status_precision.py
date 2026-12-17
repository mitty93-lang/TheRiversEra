import json, unittest
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from protected_status_precision import solve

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








class Protected(unittest.TestCase):
    def test_independent_receivers_and_bit_tradeoff(self):
        d=json.loads(Path('EXAMPLE.json').read_text());G=d['groups'];S=[-1,*range(len(G))]
        t=tuple(map(F,d['probes']));q=F(d['coarse_step']);p=F(d['origin']);r=d['ratio'];T=F(d['target']);goal=F(d['width_target'])
        M=[x for k in range(len(t)+1) for x in combinations(range(len(t)),k)]
        W={m:[oracle(tuple((a,q/r if j in m else q) for j,a in enumerate(t)),T,p,G,e) for e in S] for m in M}
        allowed={m:{i for i,v in enumerate(w) if v<=goal} for m,w in W.items() if sum(d['costs'][j] for j in m)<=9}
        assert all(not any({i,j}<=u for u in allowed.values()) for i,j in combinations(range(1,5),2))
        # Lower bounds: puncture any ordinary coordinate when none are protected;
        # puncture the sole protected coordinate when there is one.
        self.assertTrue(all(4*k>2**(k-1) for k in range(1,6)))
        self.assertTrue(all(4*(k+1)>2**k for k in range(5)))
        self.assertFalse(any(all((a^b).bit_count()>=2 for a,b in combinations(Z,2)) for Z in combinations(range(4),4)))
        row=solve(**d)['results'][0]
        self.assertEqual([min(x['ordinary_bits'] for x in row['bit_frontier'] if x['protected_bits']==k and x['feasible']) for k in range(4)],[6,5,3,0])
        C0=[0,28,19,15]
        witnesses={(0,6):[0,60,51,15],(1,5):[x|((x.bit_count()%2)<<5) for x in C0],
                   (2,3):[(x<<3)|(7 if x.bit_count()%2 else 0) for x in range(4)],(3,0):[0,3,5,6]}
        responses=0
        def compare(code,n,o,A=None):
            nonlocal responses
            for erased in range(-1,n):
                for w in range(1<<n):
                    if erased>=0 and w&(1<<erased):continue
                    viable=set()
                    for j,x in enumerate(code):
                        diff=(x^w) if erased<0 else (x^w)&~(1<<erased)
                        if not diff>>o and diff.bit_count()<=1:viable.add(j)
                    if viable:
                        responses+=1
                        self.assertTrue(any(viable<=V for V in allowed.values()))
                        if A is not None:self.assertTrue(viable<=allowed[A[erased,w]])
        for (p,o),code in witnesses.items():compare([0]+code,p+o,o)
        for x in row['bit_frontier']:
            if not x['feasible']:continue
            p,o=x['protected_bits'],x['ordinary_bits'];H=x['witness']
            A={(z['erased_position'],z['word']):tuple(z['precision_slots']) for z in H['received_actions']}
            compare(H['code_by_status'],p+o,o,A)
        print(f'160 independent retained-bin widths; 4 exact bit bounds and {responses} independently checked received words')
    def test_worked(self):
        d=json.loads(Path('EXAMPLE.json').read_text());x=solve(**d)
        self.assertEqual(x,json.loads(Path('EXAMPLE-RESULT.json').read_text()))
        self.assertTrue(x['results'][1]['bit_frontier'][0]['feasible'])
if __name__=='__main__':unittest.main()
