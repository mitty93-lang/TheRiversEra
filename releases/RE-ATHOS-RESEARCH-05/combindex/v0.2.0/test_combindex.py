import itertools,json,subprocess,sys,unittest
from combindex import solve
class Checks(unittest.TestCase):
    def test_example(self):
        self.assertEqual(solve(dict(n=5,k=3,rank=6))["subset"],[1,2,3])
    def test_oracle(self):
        for n in range(10):
            for k in range(n+1):
                for idx,c in enumerate(itertools.combinations(range(n),k)):
                    self.assertEqual(solve(dict(n=n,k=k,subset=list(c)))["rank"],idx)
                    self.assertEqual(solve(dict(n=n,k=k,rank=idx))["subset"],list(c))
    def test_bounds(self):
        self.assertEqual(solve(dict(n=0,k=0,rank=0))["subset"],[])
        self.assertEqual(solve(dict(n=512,k=1,rank=511))["subset"],[511])
    def test_large_round_trip(self):
        s=list(range(0,512,2))
        a=solve(dict(n=512,k=256,subset=s))
        self.assertEqual(solve(dict(n=512,k=256,rank=a["rank"]))["subset"],s)
        self.assertGreater(a["count"],2**500)
    def test_bad(self):
        for x in (dict(n=3,k=2,rank=3),dict(n=3,k=2,subset=[0,0]),dict(n=3,k=True,rank=0),dict(n=2,k=3,rank=0)):
            with self.assertRaises(ValueError):solve(x)
    def test_cli(self):
        p=subprocess.run([sys.executable,"combindex.py","example.json"],check=True,capture_output=True,text=True)
        self.assertEqual(json.loads(p.stdout)["subset"],[1,2,3])
