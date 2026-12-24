import unittest,itertools,tempfile,subprocess,sys
from pathlib import Path
from ensemblelens import *
from reference import bloch,matrix,purity,delta
class Test(unittest.TestCase):
    def test_reference(self):
        profiles=[tuple(F(x,3) for x in v) for v in itertools.product(range(4),repeat=6) if sum(v)==3]
        def item(w,i):return {"id":"ensemble-"+i,"components":[{"state":k,"weight":str(v)} for k,v in zip(STATES,w) if v]}
        n=0;cells=0
        for a,b in itertools.combinations(profiles,2):
            raw=canonical({"schema":SCHEMA,"cases":[{"id":"case-oracle","ensembles":[item(a,"a"),item(b,"b")]}]})
            r=analyze(raw)["cases"][0];ba,bb=bloch(a),bloch(b)
            for got,vec in zip(r["ensembles"],(ba,bb)):
                self.assertEqual(got["density_matrix"],matrix(vec));self.assertEqual(F(got["purity"]),purity(vec))
                for axis,v in zip(AXES,vec):
                    self.assertEqual(F(got["unlabelled_probabilities"][axis]["plus"]),(1+v)/2);cells+=1
            pair=r["pairs"][0];self.assertEqual(pair["same_density_matrix"],ba==bb)
            self.assertEqual(F(pair["density_trace_distance_squared"]),delta(ba,bb))
            self.assertEqual(F(pair["named_weight_total_variation"]),sum(abs(x-y) for x,y in zip(a,b))/2)
            n+=1
        self.assertEqual((len(profiles),n,cells),(56,1540,9240))
    def test_example(self):
        rows=analyze(Path("EXAMPLE.json").read_bytes())["cases"]
        x=rows[0]["pairs"][0];self.assertTrue(x["same_density_matrix"]);self.assertFalse(x["same_named_decomposition"]);self.assertEqual(x["named_weight_total_variation"],"1")
        self.assertEqual(rows[0]["ensembles"][0]["purity"],"1/2")
        self.assertEqual(rows[1]["pairs"][0]["density_trace_distance_squared"],"1/2")
    def test_invalid(self):
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' '*32769):
            with self.assertRaises(ValueError):analyze(raw)
        for val in ([{"state":"0","weight":True}],[{"state":"0","weight":"1/2"}],[{"state":"0","weight":"1/2"},{"state":"0","weight":"1/2"}],[{"state":"wrong","weight":1}]):
            o=parse(Path("EXAMPLE.json").read_bytes());o["cases"][0]["ensembles"][0]["components"]=val
            with self.assertRaises(ValueError):analyze(canonical(o))
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"report.json"
            def call(*a):return subprocess.run([sys.executable,"-B","ensemblelens.py",*map(str,a)],capture_output=True)
            r=call("study","EXAMPLE.json",out);self.assertEqual(r.returncode,0,r.stderr);pin=r.stdout.decode().strip()
            self.assertEqual(call("verify",out,pin).returncode,0);self.assertEqual(call("study","EXAMPLE.json",out).returncode,2)
            obj=parse(out.read_bytes());obj["cases"][0]["pairs"][0]["same_density_matrix"]=False;out.write_bytes(canonical(obj))
            self.assertEqual(call("verify",out,sha(out.read_bytes())).returncode,2)
    def test_optimized_package_omission(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"broken.zip";code="import package; package.NAMES=tuple(x for x in package.NAMES if x!='ensemblelens.py'); package.build(__import__('pathlib').Path("+repr(str(out))+"))"
            r=subprocess.run([sys.executable,"-OB","-c",code],capture_output=True);self.assertNotEqual(r.returncode,0,r.stderr);self.assertFalse(out.exists())
if __name__=="__main__":unittest.main()
