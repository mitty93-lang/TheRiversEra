import json,subprocess,sys,unittest
from fractions import Fraction as F
from itertools import permutations
from random import Random
from scan_deadline import solve
class T(unittest.TestCase):
    def test_ticked_exhaustive(self):
        g=Random(6502026)
        for n in range(2,7):
            for _ in range(18):
                d=[g.randint(1,3) for i in range(n)];T=sum(d);q=g.randrange(T)
                w=[[g.randint(1,7) for i in range(T)] for x in d];N=sum(map(sum,w))
                def score(o):
                    ends={};elapsed=0
                    for i in o:elapsed+=d[i];ends[elapsed%T]=i
                    misses=delays=0
                    for i,row in enumerate(w):
                        for t,k in enumerate(row):
                            j=t
                            while ends.get(j%T)!=i:j+=1
                            misses+=k*(j-t>q);delays+=k*(j-t)
                    return misses,delays,o
                allorders=list(map(score,permutations(range(n))))
                x=solve(d,w,q)
                for label,j in [("deadline_first",0),("mean_first",1)]:
                    m,v,o=min(allorders,key=lambda t:(t[j],t[1-j],t[2]))
                    self.assertEqual((F(x[label]["miss_fraction"]),F(x[label]["mean_delay"]),x[label]["order"]),(F(m,N),F(v,N),o))
    def test_cli(self):
        x=json.loads(subprocess.check_output([sys.executable,"-I","-B","scan_deadline.py","EXAMPLE.json"]))
        self.assertEqual(x["deadline_first"]["miss_fraction"],"14/27")
        self.assertEqual(x["mean_first"]["miss_fraction"],"5/9")
        self.assertEqual(x["deadline_first"]["mean_delay"],"25/27")
if __name__=="__main__":unittest.main()
