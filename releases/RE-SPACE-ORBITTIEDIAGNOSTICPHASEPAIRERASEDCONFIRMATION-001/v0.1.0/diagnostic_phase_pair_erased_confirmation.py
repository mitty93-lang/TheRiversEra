from itertools import product
from diagnostic_phase_pair_survival import scenarios,PAIRS
# columns are first ready, second ready, and both ready
BITS=((1,1,1),(1,0,0),(0,1,0))
def guarantee(v,sequence,flips=1,erasures=1):
    words=[tuple(s[j] for j in sequence) for s in BITS]
    worst=None
    for y in product((0,1,None),repeat=len(sequence)):
        if y.count(None)>erasures:continue
        agree=[v[i] for i,w in enumerate(words) if sum(a is not None and a!=b for a,b in zip(y,w))<=flips]
        if agree:
            n=len(set.intersection(*(set(s) for s in agree)))
            worst=n if worst is None else min(worst,n)
    return worst
def report():
    s=scenarios()
    designs=[seq for n in (3,4) for seq in product(range(3),repeat=n)]
    return {p:{seq:guarantee((s[p],s[(p[0],)],s[(p[1],)]),seq) for seq in designs} for p in PAIRS}
if __name__=="__main__":
    for p,s in report().items():
        print(tuple(j+1 for j in p),[max(v for a,v in s.items() if len(a)==i) for i in (3,4)],{x for x,v in s.items() if len(x)==4 and v==max(s.values())})
