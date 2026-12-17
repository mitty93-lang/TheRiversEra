"""Independent literal received-word sets and graph clique enumeration."""
import itertools as it
import json
from pathlib import Path
import unittest
from erasure_locality import frontier

def received(word,p,mode):
    n=len(word)
    slots=range(n) if mode=='either' else range(p,n) if mode=='ordinary' else range(p) if mode=='protected' else []
    for lost in (-1,*slots):
        for wrong in (-1,*range(p,n)):
            if wrong==lost!=-1:
                continue
            yield ''.join('?' if k==lost else str(1-int(c)) if k==wrong else c for k,c in enumerate(word))

def maximum(p,o,mode):
    words=(''.join(w) for w in it.product('01',repeat=p+o))
    words=[set(received(w,p,mode)) for w in words]
    # By XOR translation any complete code can be moved to contain zero.
    pool=[i for i in range(1,len(words)) if words[0].isdisjoint(words[i])]
    graph={i:{j for j in pool if j>i and words[i].isdisjoint(words[j])} for i in pool}
    def extend(pool,need):
        if not need:
            return True
        if len(pool)<need:
            return False
        return any(extend(pool&graph[i],need-1) for i in pool)
    return next(k for k in (4,3,2,1) if extend(set(pool),k-1))

class Acceptance(unittest.TestCase):
    def test_all_budget_rectangles(self):
        bysize={s:frontier(s,6,3) for s in (2,3,4)}
        for mode in bysize[4]:
            for p,o in it.product(range(4),range(7)):
                value=maximum(p,o,mode)
                for s in bysize:
                    rows=bysize[s][mode]
                    self.assertEqual(s<=value,any(x['protected']<=p and x['ordinary']<=o for x in rows),(s,mode,p,o))
            for rows in (v[mode] for v in bysize.values()):
                for x in rows:
                    sets=[set(received(w,x['protected'],mode)) for w in x['words']]
                    self.assertTrue(all(a.isdisjoint(b) for a,b in it.combinations(sets,2)))
    def test_frozen_cli_result(self):
        root=Path(__file__).resolve().parent
        self.assertEqual(frontier(**json.loads((root/'EXAMPLE.json').read_bytes())),json.loads((root/'EXAMPLE-RESULT.json').read_bytes()))
