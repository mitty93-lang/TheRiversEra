import unittest,itertools,tempfile,subprocess,sys
from collections import deque
from fractions import Fraction
from pathlib import Path
from tabletrail import *
from reference import step
RAW=Path("EXAMPLE.csv").read_bytes();META=Path("EXAMPLE-META.json").read_bytes()
TINY=b"date,A,B\n2026-01-01,1,\n2026-01-02,2,3\n"
TM=b'{"title":"Toy","units":{"A":"x","B":"x"}}'
def snap(s):return s.mode,s.row,s.col,s.index,tuple(s.marks)
class Test(unittest.TestCase):
    def test_exhaustive(self):
        start=snap(Session(TINY,TM));seen={start};queue=deque([(start,[])]);count=0
        while queue:
            state,h=queue.popleft()
            if state[0] in ("approved","closed"):continue
            for key in ("advance","select"):
                s=Session(TINY,TM)
                for k in h:s.event(k)
                s.event(key);expected=step(state,key,2,2);self.assertEqual(snap(s),expected);count+=1
                if expected not in seen:seen.add(expected);queue.append((expected,h+[key]))
        self.assertEqual(len(seen),3120);self.assertEqual(count,5200)
    def test_rational_comparisons(self):
        s=Session(RAW,META);n=0
        vals=[(0,0,"2","pieces"),(1,0,"5","pieces"),(2,0,"4","pieces"),(0,1,"1/2","pieces"),(1,1,None,"pieces"),(2,1,"5/4","pieces"),(0,2,"3","pages"),(1,2,"7","pages"),(2,2,"9","pages")]
        for a,b in itertools.permutations(vals,2):
            s.marks=[a[:2],b[:2]];p=s.body()["comparisons"][0]
            if a[3]!=b[3]:self.assertEqual(p["kind"],"different units")
            elif a[2] is None or b[2] is None:self.assertEqual(p["kind"],"missing value")
            else:self.assertEqual(Fraction(p["right_minus_left"]),Fraction(b[2])-Fraction(a[2]))
            n+=1
        self.assertEqual(n,72)
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"out.json";args=["study","EXAMPLE.csv","EXAMPLE-META.json",out]
            def call(args,keys=b""):return subprocess.run([sys.executable,"-B","tabletrail.py",*map(str,args)],input=keys,capture_output=True)
            keys=b"\n"*4+b" \n"+b" \n"+b"\n"*4+b" \n"+b"\n"*5+b" \n\n \n"
            r=call(args,keys);self.assertEqual(r.returncode,0,r.stderr);self.assertTrue(out.exists())
            pin=r.stdout.decode().strip();self.assertEqual(call(["verify",out,pin]).returncode,0)
            rec=exact_json(out.read_bytes());self.assertEqual(rec["comparisons"][0]["right_minus_left"],"3")
            self.assertEqual(call(args,keys).returncode,2)
            rec["comparisons"][0]["right_minus_left"]="9";out.write_bytes(canonical(rec))
            self.assertEqual(call(["verify",out,sha(out.read_bytes())]).returncode,2)
            out.unlink();self.assertEqual(call(args).returncode,0);self.assertFalse(out.exists())
            self.assertEqual(call(args,b"x\n").returncode,2)
    def test_invalid(self):
        for rd,md in ((b'\xff',META),(RAW,b'{"title":1,"title":2}'),(b'date,A\n2026-01-01,1\n2026-01-01,2\n',TM),(RAW,b'{}'),(RAW,b' '*65537)):
            with self.assertRaises(ValueError):Session(rd,md)
        s=Session(RAW,META);s.marks=[(i//3,i%3) for i in range(8)];s.row=2;s.col=2;s.index=4
        with self.assertRaises(ValueError):s.event("select")
    def test_optimized_packager_omission(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);dest=root/"incomplete.zip"
            code="import package; package.NAMES=tuple(x for x in package.NAMES if x!='tabletrail.py'); package.build(__import__('pathlib').Path("+repr(str(dest))+"))"
            r=subprocess.run([sys.executable,"-OB","-c",code],capture_output=True)
            self.assertNotEqual(r.returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
