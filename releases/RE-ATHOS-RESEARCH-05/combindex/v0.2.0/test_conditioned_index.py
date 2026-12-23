import unittest,random
from itertools import product,combinations
from conditioned_index import solve
class Test(unittest.TestCase):
 def test_filtered_independent(self):
    rng=random.Random(1310);cases=empty=0
    for n in range(0,9):
      for i in range(120):
        c=[rng.randrange(3) for _ in range(n)];k=rng.randrange(n+1)
        b=[sorted([rng.randrange(n+1),rng.randrange(n+1)]) for _ in range(3)]
        if i%4==0:b=[[0,n]]*3
        fixed=[rng.randrange(3) for _ in range(n)];required=[j for j,x in enumerate(fixed) if x==1];excluded=[j for j,x in enumerate(fixed) if x==2]
        if i%3==0:required=[];excluded=[]
        d={"colors":c,"bounds":b,"k":k,"required":required,"excluded":excluded}
        expected=[list(s) for s in combinations(range(n),k) if set(required)<=set(s) and not set(s)&set(excluded) and all(lo<=sum(c[j]==g for j in s)<=hi for g,(lo,hi) in enumerate(b))]
        if not expected:
          with self.assertRaises(ValueError):solve(d|{"rank":0})
          empty+=1;continue
        for j,s in enumerate(expected):
          x=solve(d|{"rank":j});self.assertEqual((x["count"],x["rank"],x["subset"]),(len(expected),j,s));self.assertEqual(x,solve(d|{"subset":s}));cases+=1
    print("Exact independently enumerated conditioned rank round trips:",cases,"infeasible scenarios:",empty)
 def test_large(self):
    d={"colors":[i%4 for i in range(128)],"bounds":[[4,12]]*4,"k":32,"required":[0,17,33],"excluded":[1,4,19,127]}
    a=solve(d|{"rank":0});r=a["count"]//2;z=solve(d|{"rank":r});self.assertEqual(solve(d|{"subset":z["subset"]}),z);self.assertTrue(set(d["required"])<=set(z["subset"]));self.assertFalse(set(d["excluded"])&set(z["subset"]))
 def test_conflict(self):
    d={"colors":[0,1],"bounds":[[0,2],[0,2]],"k":1,"required":[0],"excluded":[0]}
    with self.assertRaises(ValueError):solve(d|{"rank":0})
    with self.assertRaises(ValueError):solve(d|{"excluded":[],"subset":[1]})
if __name__=="__main__":unittest.main()
