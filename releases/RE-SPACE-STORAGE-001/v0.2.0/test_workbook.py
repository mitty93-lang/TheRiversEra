import itertools,pathlib,subprocess,sys,tempfile,unittest,zipfile
from fractions import Fraction as F
from workbook import result,packet,wire,sha
ROOT=pathlib.Path(__file__).resolve().parent
def case(initial,limit,fraction):return dict(label="toy",initial=initial,limit=limit,credited_fraction=fraction)
def worksheet(turns,c):return wire(dict(schema="eclipsebuffer.classroom.v2",turns=[dict(given=g,requested=r) for g,r in turns],cases=[c]))
class Tests(unittest.TestCase):
    def test_reference(self):
        count=0
        for given,requested,initial,extra,fraction in itertools.product(itertools.product(range(3),repeat=2),itertools.product(range(3),repeat=2),range(3),range(3),("1","3/4","1/2")):
            limit=initial+extra;turns=list(zip(given,requested));a=result(worksheet(turns,case(initial,limit,fraction)))["cases"][0]
            # Separate closed-form prefix calculation in quarter-token integers; no copied recurrence.
            coeff={"1":4,"3/4":3,"1/2":2}[fraction]
            prefix=[4*initial+coeff*sum(given[:k])-4*sum(requested[:k]) for k in (0,1,2)]
            flags=[i for i,p in enumerate(prefix[1:],1) if p<0 or p>4*limit]
            self.assertEqual([F(t["end"]) for t in a["turns"]],[F(p,4) for p in prefix[1:]])
            self.assertEqual(a["flagged_turns"],flags);self.assertEqual(a["all_within"],not flags)
            self.assertEqual(a["returns_to_initial"],prefix[-1]==prefix[0])
            self.assertEqual(F(a["uncredited_tokens"]),F((4-coeff)*sum(given),4))
            count+=1
        self.assertEqual(count,2187)
    def test_example(self):
        a=result((ROOT/"example.json").read_bytes())["cases"]
        self.assertEqual([r["all_within"] for r in a],[True,False,False,True])
        self.assertEqual([r["ending_tokens"] for r in a],["0","0","-3/2","2"])
        self.assertEqual([r["flagged_turns"] for r in a],[[],[1],[3],[]])
    def test_invalid(self):
        c=case(0,2,"1")
        for t,x in [([(True,0),(0,1)],c), ([(1,0),(0,-1)],c), ([(1,0),(0,1)],dict(c,credited_fraction="0")), ([(1,0),(0,1)],dict(c,extra=1)), ([(1,0),(0,1)],dict(c,initial=3))]:
            with self.assertRaises(ValueError):result(worksheet(t,x))
    def test_cli(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t)/"w.zip";example=ROOT/"example.json"
            def cli(mode):return subprocess.run([sys.executable,"-B",str(ROOT/"workbook.py"),mode,str(example),str(p)],capture_output=True)
            self.assertEqual(cli("export").returncode,0);self.assertEqual(cli("verify").returncode,0);self.assertEqual(cli("export").returncode,2)
            b=p.read_bytes();self.assertEqual(b,packet(example.read_bytes()))
            with zipfile.ZipFile(p) as z:
                self.assertIsNone(z.testzip())
                for l in z.read("SHA256SUMS").decode().splitlines():
                    h,n=l.split("  ");self.assertEqual(sha(z.read(n)),h)
            p.write_bytes(b"bad");self.assertEqual(cli("verify").returncode,2)
if __name__=="__main__":unittest.main()
