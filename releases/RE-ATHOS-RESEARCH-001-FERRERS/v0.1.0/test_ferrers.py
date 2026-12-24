import unittest,tempfile,subprocess,sys
from pathlib import Path
from ferrers import *
from reference import unordered,mirror,diagonal
class Test(unittest.TestCase):
    def test_reference(self):
        count=0;cases=0;compositions=0
        for n in range(17):
            ref=unordered(n);compositions+=1 if n==0 else 1<<(n-1)
            self.assertEqual(set(parts(n,n)),ref)
            for p in ref:
                self.assertEqual(transpose(p),mirror(p));self.assertEqual(transpose(transpose(p)),p)
                self.assertEqual(square(p),len(diagonal(p)));count+=1
                if p==mirror(p):self.assertEqual(odd_hooks(p),diagonal(p))
            for r,c in [(1,16),(3,5),(4,4),(16,16)]:
                raw=canonical({"schema":SCHEMA,"cases":[{"id":"case-ref","total":n,"max_rows":r,"max_columns":c}]})
                got=analyze(raw)["cases"][0]
                want={p for p in ref if len(p)<=r and max(p,default=0)<=c}
                self.assertEqual({tuple(x["parts"]) for x in got["diagrams"]},want)
                dist={}
                for p in want:k=str(len(diagonal(p)));dist[k]=dist.get(k,0)+1
                self.assertEqual(got["durfee_square_distribution"],dist)
                hooks={tuple(diagonal(p)) for p in ref if p==mirror(p)}
                odds={p for p in ref if len(set(p))==len(p) and all(i%2 for i in p)}
                self.assertEqual(hooks,odds);self.assertEqual(got["distinct_odd_partition_count"],len(odds))
                cases+=1
        self.assertEqual((count,cases,compositions),(915,68,65536))
    def test_example(self):
        cases=analyze(Path("EXAMPLE.json").read_bytes())["cases"]
        self.assertEqual(cases[0]["rectangle_count"],2);self.assertEqual(cases[0]["unrestricted_count"],7)
        self.assertEqual(cases[2]["rectangle_count"],1);self.assertEqual(cases[2]["diagrams"][0]["parts"],[])
        self.assertEqual(cases[2]["distinct_odd_partition_count"],1)
    def test_invalid(self):
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' '*32769):
            with self.assertRaises(ValueError):analyze(raw)
        for key,val in (("total",True),("total",17),("max_rows",0),("max_columns",2.5),("id","bad")):
            obj=json.loads(Path("EXAMPLE.json").read_bytes());obj["cases"][0][key]=val
            with self.assertRaises(ValueError):analyze(canonical(obj))
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"report.json"
            def call(*a):return subprocess.run([sys.executable,"-B","ferrers.py",*map(str,a)],capture_output=True)
            r=call("study","EXAMPLE.json",out);self.assertEqual(r.returncode,0,r.stderr);pin=r.stdout.decode().strip()
            self.assertEqual(call("verify",out,pin).returncode,0);self.assertEqual(call("study","EXAMPLE.json",out).returncode,2)
            obj=json.loads(out.read_bytes());obj["cases"][0]["rectangle_count"]=8;out.write_bytes(canonical(obj))
            self.assertEqual(call("verify",out,sha(out.read_bytes())).returncode,2)
    def test_optimized_package_omission(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"broken.zip";code="import package; package.NAMES=tuple(x for x in package.NAMES if x!='ferrers.py'); package.build(__import__('pathlib').Path("+repr(str(out))+"))"
            r=subprocess.run([sys.executable,"-OB","-c",code],capture_output=True)
            self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
if __name__=="__main__":unittest.main()
