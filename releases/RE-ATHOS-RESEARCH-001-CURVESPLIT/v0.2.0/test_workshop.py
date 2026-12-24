import itertools,json,pathlib,subprocess,sys,tempfile,unittest,zipfile
from fractions import Fraction as F
from workshop import *
ROOT=Path(__file__).resolve().parent
def independent(points,t):
    # Power basis expansion, independent of native subdivision and Bernstein sum.
    q=[tuple(map(F,p)) for p in points]
    out=[]
    for i in range(2):
        a,b,c,d=(p[i] for p in q)
        out.append(a+3*(b-a)*t+3*(a-2*b+c)*t*t+(-a+3*b-3*c+d)*t*t*t)
    return tuple(out)
class Tests(unittest.TestCase):
    def test_exact_reference(self):
        n=0
        shapes=[[[a,0],[1,b],[-1,a],[b,-1]] for a,b in itertools.product((-2,0,2),repeat=2)]
        partitions=[[],["1/2"],["1/3","2/3"],["1/4","1/2","3/4"],["1/5","2/5","3/5","4/5"]]
        for p,s in itertools.product(shapes,partitions):
            row=inspect({"id":"case-test","points":p,"splits":s})
            self.assertEqual(len(row["pieces"]),len(s)+1)
            for piece in row["pieces"]:
                a,b=map(F,piece["interval"])
                for u in (F(0),F(1,7),F(2,7),F(3,7),F(4,7),F(5,7),F(6,7),F(1)):
                    self.assertEqual(independent(piece["coefficients"],u),independent(p,a+(b-a)*u));n+=1
        self.assertEqual(n,1080)
    def test_example(self):
        r=study((ROOT/"example.json").read_bytes());self.assertEqual(r,json.loads((ROOT/"EXPECTED.json").read_bytes()))
        self.assertEqual(r["cases"][0]["pieces"][0]["samples"][-1]["piece_value"],["29/32","45/32"])
        for p in r["cases"][1]["pieces"]:self.assertTrue(all(s["piece_value"]==["1","2"] for s in p["samples"]))
    def test_bad(self):
        p=[[0,0],[1,3],[3,1],[4,0]]
        for s in (["1/2","1/2"],["2/3","1/3"],[0],[1],["1/101"],[True],["1/0"]):
            with self.assertRaises((ValueError,ArithmeticError)):inspect({"id":"case-test","points":p,"splits":s})
        for pp in (p[:3],[[True,0],*p[1:]],[[21,0],*p[1:]]):
            with self.assertRaises(ValueError):inspect({"id":"case-test","points":pp,"splits":[]})
        with self.assertRaises(ValueError):study(b'{"schema":"athos.curvesplit.classroom.v1","cases":[],"cases":[]}')
    def test_cli(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t)/"lesson.zip"
            def cli(mode):return subprocess.run([sys.executable,"-B",str(ROOT/"workshop.py"),mode,str(ROOT/"example.json"),str(p)],capture_output=True)
            self.assertEqual(cli("export").returncode,0);self.assertEqual(cli("verify").returncode,0);self.assertEqual(cli("export").returncode,2)
            with zipfile.ZipFile(p) as z:
                for l in z.read("SHA256SUMS").decode().splitlines():
                    h,k=l.split("  ",1);self.assertEqual(sha(z.read(k)),h)
            p.write_bytes(b"bad");self.assertEqual(cli("verify").returncode,2)
if __name__=="__main__":unittest.main()
