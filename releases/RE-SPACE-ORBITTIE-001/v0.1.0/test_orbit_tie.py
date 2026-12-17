from itertools import product
import json,subprocess,sys,unittest
from orbit_tie import solve

def oracle(cap,rows):
    states=list(product(*(range(k+1) for k in cap)))
    for bound in range(3):
        for initial in states:
            possible={initial}
            for da,ga,db,gb in rows:
                following=set()
                for a,b in possible:
                    for x,y,q in product(range(ga+1),range(gb+1),range(-bound,bound+1)):
                        s,t=a+x-da-q,b+y-db+q
                        if (s,t) in states:following.add((s,t))
                possible=following
            if initial in possible:return bound
class T(unittest.TestCase):
    def test_direct_transfer_and_generation_control(self):
        n=0
        for choices in product(range(2),repeat=8):
            rows=[choices[:4],choices[4:]]
            for cap in ([0,0],[0,1],[1,1],[2,1]):
                z=solve(cap,rows);self.assertEqual(z["minimum_peak_transfer"],oracle(cap,rows))
                if z["witness"]:
                    self.assertEqual(z["witness"][0][0],z["witness"][-1][1])
                    for (s,t,q),(a,b,c,d) in zip(z["witness"],rows):
                        self.assertTrue(0<=t[0]-s[0]+a+q<=b and 0<=t[1]-s[1]+c-q<=d)
                n+=1
        self.assertEqual(n,1024)
    def test_cli(self):
        v=json.loads(subprocess.check_output([sys.executable,"-I","-B","orbit_tie.py","EXAMPLE.json"]))
        self.assertEqual(v["minimum_peak_transfer"],1)
        self.assertEqual(solve([4,0],[[0,2,0,0],[0,2,0,0],[0,0,2,0],[0,0,2,0]])["minimum_peak_transfer"],2)
        self.assertEqual(solve([0,0],[[0,4,4,0]])["minimum_peak_transfer"],4)
if __name__=="__main__":unittest.main()
