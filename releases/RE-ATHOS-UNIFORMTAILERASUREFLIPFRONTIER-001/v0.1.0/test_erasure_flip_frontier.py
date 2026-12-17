import itertools
import unittest
from random import Random
from erasure_flip_frontier import frontier


def oracle(width, erase, flips):
    group=[i for i,w in enumerate(width) for _ in range(w)]
    N=len(group)
    def allowed(ix,budget):
        count=tuple(sum(group[p]==i for p in ix) for i in range(len(width)))
        return any(all(x<=y for x,y in zip(count,b)) for b in budget)
    removed=[]
    for mask in itertools.product((False,True),repeat=N):
        selected={i for i,t in enumerate(mask) if t}
        if not allowed(selected,erase):continue
        signs=[]
        alive=set(range(N))-selected
        for k in range(len(alive)+1):
            signs.extend(set(x) for x in itertools.combinations(alive,k) if allowed(x,flips))
        removed.append((selected,signs))
    def received(bits):
        return {tuple('*' if k in gone else bits[k]^(k in error) for k in range(N))
                for gone,signs in removed for error in signs}
    zero=received([0]*N)
    ds=list(itertools.product(*(range(w+1) for w in width)))
    bad=set()
    for d in ds:
        candidate=[int(j<di) for w,di in zip(width,d) for j in range(w)]
        if zero & received(candidate):bad.add(d)
    def le(a,b):return all(x<=y for x,y in zip(a,b))
    good=set(ds)-bad
    return sorted(x for x in bad if not any(x!=y and le(x,y) for y in bad)),sorted(x for x in good if not any(x!=y and le(y,x) for y in good)),len(ds)


class Tests(unittest.TestCase):
    def test_budgets_against_literal_output_sets(self):
        r=Random(20401217)
        n=0
        for k in range(72):
            widths=r.choice([(3,2),(2,3),(3,1),(1,3),(2,2,1),(1,2,2),(3,)])
            shapes=[list(itertools.product(*(range(w+1) for w in widths)))]*2
            e,f=[r.sample(s,r.randrange(1,min(5,len(s))+1)) for s in shapes]
            a,b,c=oracle(widths,e,f)
            v=frontier(widths,e,f);n+=c
            self.assertEqual((a,b),(list(map(tuple,v["max_confusable"])),list(map(tuple,v["min_separated"]))))
        self.assertGreater(n,700)
        print(f"72 localized budget profiles / {n} literal received-set pair checks")
  
    def test_xor_and_cap_edges(self):
        self.assertEqual(frontier([1,1],[[0,0]],[[0,0]])["min_separated"],[[0,1],[1,0]])
        self.assertEqual(frontier([1,1],[[0,0]],[[1,0],[0,1]])["min_separated"],[])
        self.assertEqual(frontier([8,0],[[0,0],[1,0]],[[1,0]])["min_separated"],[[4,0]])
        for invalid in ([],[[True,0]],[[9,0]],[[1,0,0]]):
            with self.assertRaises(ValueError):frontier([8,0],invalid,[[0,0]])

    def test_ordinary_only_to_pooled(self):
        widths=[4,3];e=[[1,1]]
        x=frontier(widths,e,[[1,0]])
        y=frontier(widths,e,[[1,0],[0,1]])
        self.assertEqual(x["min_separated"],[[0,2],[4,0]])
        self.assertEqual(y["min_separated"],[[2,3],[3,2],[4,0]])
        self.assertEqual(y["max_confusable"],[[1,3],[2,2],[3,1]])

if __name__=="__main__":unittest.main()
