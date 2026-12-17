import json,sys,subprocess,unittest
from itertools import product
from fractions import Fraction as F
from conditional_window import solve

def grid(n):
    for a in product(range(n+1),repeat=3):
        if sum(a)<=n:yield (*a,n-sum(a))

def direct(interval,t,c):
    a,b=map(F,interval)
    u=max(a,t)
    if u>=b:return F(0)
    return (b-u)/(b-a)*((u+b)/2-t-c)

class Check(unittest.TestCase):
    def test_independent_exact_grid(self):
        profiles=[(i,i+1) for i in range(4)]
        bins={}
        for a in grid(18):
            key=(sum(i*x for i,x in enumerate(a)),sum(i*i*x for i,x in enumerate(a)))
            bins.setdefault(key,[]).append(a)
        keys=sorted(set((3*sum(i*x for i,x in enumerate(a)),3*sum(i*i*x for i,x in enumerate(a))) for a in grid(6)))
        n=0
        for u,v in keys[::3]:
            for c in map(F,("1/4","3/4","3/2")):
                z=solve(profiles,F(1,2)+F(u,18),F(1,3)+F(u+v,18),c,[-1,5],3)
                self.assertTrue(z["feasible"])
                end=F(-1)
                for item in z["intervals"]:
                    l,h=map(F,item["interval"])
                    self.assertEqual(l,end);end=h
                    for k in range(5):
                        t=l+(h-l)*F(k,4)
                        score=[direct(s,t,c) for s in profiles]
                        o=max(sum(F(x,18)*e for x,e in zip(w,score)) for w in bins[(u,v)])
                        if item["status"]=="safe":self.assertLessEqual(o,0)
                        if item["status"]=="unsafe":self.assertGreater(o,0)
                        n+=1
                self.assertEqual(end,5)
        print(f"{n} independent exact certificate point checks")
    def test_cli_nonmonotonic_example_and_exhaustion(self):
        cmd=[sys.executable,"-I","-B","conditional_window.py","EXAMPLE.json"]
        z=json.loads(subprocess.check_output(cmd))
        for x,c in ((0,"safe"),(1,"unsafe"),(2,"safe"),(5,"safe")):
            self.assertIn(c,{r["status"] for r in z["intervals"] if F(r["interval"][0])<=x<=F(r["interval"][1])})
        self.assertEqual([sum(direct(p,F(x),F(3)) for p in [(0,1),(4,5)])/2 for x in (0,1,2)], [F(-1,2),F(1,4),F(-1,4)])
        self.assertFalse(solve([[0,1]],F(1,2),1,0,[0,1],1)["feasible"])

if __name__=="__main__":unittest.main()
