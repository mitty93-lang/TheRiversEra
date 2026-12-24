import unittest,random,tempfile,subprocess,sys
from pathlib import Path
from fractions import Fraction as F
from interpproof import *
from reference import lagrange
class Test(unittest.TestCase):
    def test_reference(self):
        rng=random.Random(210)
        grid=[F(i,2) for i in range(-12,13)]
        checks=0;omits=0
        for i in range(150):
            nodes=[(x,F(rng.randint(-12,12),rng.choice([1,2,3,4,5]))) for x in rng.sample(grid,2+i%5)]
            p,cols,proof=solve(nodes)
            self.assertEqual(len(p),len(nodes))
            for x in [F(-7),F(7),F(0),F(2,3),F(-1,3),F(1,7)]:
                self.assertEqual(evaluate(p,x),lagrange(nodes,x));checks+=1
            for j,(x,y) in enumerate(nodes):
                shorter=nodes[:j]+nodes[j+1:]
                q,_,_=solve(shorter)
                self.assertEqual(evaluate(q,x),lagrange(shorter,x));omits+=1
        self.assertEqual((checks,omits),(900,600))
    def test_examples(self):
        cases=analyze(Path("EXAMPLE.json").read_bytes())["cases"]
        self.assertEqual(cases[0]["power_coefficients"],["0","0","1"]);self.assertEqual(cases[0]["degree"],2)
        self.assertEqual(cases[0]["checks"][1]["difference"],"1")
        self.assertEqual(cases[1]["power_coefficients"],["1","2","0"])
        self.assertTrue(all(c["equal"] for c in cases[1]["checks"]))
        self.assertIsNone(cases[2]["degree"])
    def test_invalid(self):
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' '*32769):
            with self.assertRaises(ValueError):analyze(raw)
        for key,v in (("nodes",[[0,1],[0,2]]),("nodes",[[False,1],[1,2]]),("nodes",[[0,1],[1.0,2]]),("checks",[[0,3]]),("checks",[[1,1],[1,2]]),("nodes",[[0,1],[13,2]])):
            obj=json.loads(Path("EXAMPLE.json").read_bytes());obj["cases"][0][key]=v
            with self.assertRaises(ValueError):analyze(canonical(obj))
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"report.json"
            def call(*args):return subprocess.run([sys.executable,"-B","interpproof.py",*map(str,args)],capture_output=True)
            r=call("study","EXAMPLE.json",out);self.assertEqual(r.returncode,0,r.stderr);pin=r.stdout.decode().strip()
            self.assertEqual(call("study","EXAMPLE.json",out).returncode,2)
            self.assertEqual(call("verify",out,pin).returncode,0)
            obj=json.loads(out.read_bytes());obj["cases"][0]["checks"][0]["equal"]=False;out.write_bytes(canonical(obj))
            self.assertEqual(call("verify",out,sha(out.read_bytes())).returncode,2)
            self.assertEqual(call("verify",out,pin).returncode,2)
    def test_optimized_packager_omission(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"broken.zip";code="import package; package.NAMES=tuple(x for x in package.NAMES if x!='interpproof.py'); package.build(__import__('pathlib').Path("+repr(str(out))+"))"
            r=subprocess.run([sys.executable,"-OB","-c",code],capture_output=True)
            self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
if __name__=="__main__":unittest.main()
