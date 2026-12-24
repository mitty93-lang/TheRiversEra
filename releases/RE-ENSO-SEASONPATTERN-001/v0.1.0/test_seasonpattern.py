import unittest,itertools,tempfile,subprocess,sys
from pathlib import Path
from seasonpattern import *
from reference import membership
class Test(unittest.TestCase):
    def test_exhaustive(self):
        n=0;refcells=0
        for v in itertools.product(map(Decimal,["-.5","0",".5"]),repeat=6):
            for t,m in itertools.product(map(Decimal,[".4",".5",".6"]),[1,3,5]):
                r=classify(v,t,m);want=membership(v,t,m);self.assertEqual(r["membership"],want)
                seen=[]
                for e in r["events"]:
                    lo,hi=e["start"]-1,e["end"];self.assertGreaterEqual(hi-lo,m)
                    sign=1 if e["kind"]=="positive" else -1
                    self.assertTrue(all(x==sign for x in want[lo:hi]))
                    self.assertEqual(e["touches_start"],lo==0);self.assertEqual(e["touches_end"],hi==len(v))
                    self.assertEqual(e["extreme"],fmt(max(v[lo:hi]) if sign>0 else min(v[lo:hi])))
                    seen.extend(range(lo,hi))
                self.assertEqual(seen,[i for i,x in enumerate(want) if x]);n+=1;refcells+=len(v)
            ev,_=native_baseline(v);self.assertEqual(ev,classify(v,Decimal(".5"),5)["events"])
        self.assertEqual((n,refcells),(6561,39366))
    def test_examples(self):
        row=analyze(Path("EXAMPLE.json").read_bytes())["cases"]
        self.assertEqual([e["length"] for e in row[0]["baseline"]["events"]],[5,5])
        self.assertEqual(row[0]["alternatives"][1]["new_members"],1)
        self.assertEqual(row[0]["alternatives"][2]["removed_members"],10)
        self.assertEqual(row[1]["baseline"]["events"],[]);self.assertEqual(row[1]["alternatives"][0]["new_members"],4)
    def test_invalid(self):
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' '*32769):
            with self.assertRaises(ValueError):analyze(raw)
        for key, val in (("values",[1.2]*6),("values",[True]*6),("values",["5.1"]*6),("rules",[{"threshold":0,"minimum_length":3}]),("rules",[{"threshold":"0.5","minimum_length":True}]),("rules",[{"threshold":"0.5","minimum_length":3}]*2)):
            obj=json.loads(Path("EXAMPLE.json").read_bytes());obj["cases"][0][key]=val
            with self.assertRaises(ValueError):analyze(canonical(obj))
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"report.json"
            def call(*a):return subprocess.run([sys.executable,"-B","seasonpattern.py",*map(str,a)],capture_output=True)
            r=call("study","EXAMPLE.json",out);self.assertEqual(r.returncode,0,r.stderr);pin=r.stdout.decode().strip()
            self.assertEqual(call("verify",out,pin).returncode,0);self.assertEqual(call("study","EXAMPLE.json",out).returncode,2)
            obj=json.loads(out.read_bytes());obj["cases"][0]["alternatives"][0]["new_members"]=9;out.write_bytes(canonical(obj))
            self.assertEqual(call("verify",out,sha(out.read_bytes())).returncode,2)
    def test_optimized_package_omission(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"broken.zip";code="import package; package.NAMES=tuple(x for x in package.NAMES if x!='seasonpattern.py'); package.build(__import__('pathlib').Path("+repr(str(out))+"))"
            r=subprocess.run([sys.executable,"-OB","-c",code],capture_output=True)
            self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
if __name__=="__main__":unittest.main()
