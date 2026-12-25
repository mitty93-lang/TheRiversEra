import json,itertools,unittest,tempfile,subprocess,sys,hashlib,shutil
from pathlib import Path
from fractions import Fraction as F
from unittest.mock import patch
import rootcards as m
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
    def test_example(self):
        r=m.evaluate((H/"EXAMPLE.json").read_bytes());self.assertEqual(r["degree"],6);self.assertEqual([x["distinct_interior"] for x in r["intervals"]],[3,1,0,0]);self.assertEqual([x["multiplicity_interior"] for x in r["intervals"]],[6,1,0,0]);self.assertEqual([x["native_status"] for x in r["intervals"]],["checked","endpoint-held","endpoint-held","checked"])
    def test_independent_counts(self):
        n=0
        allroots=[F(-2),F(-1,2),F(0),F(3,2),F(2)]
        for roots in itertools.combinations(allroots,3):
            for mults in ((1,1,1),(2,1,2),(1,3,2)):
                options=list(itertools.combinations([F(-3),*allroots,F(3)],2))
                for a,b in options:
                    o={"schema":m.SCHEMA,"title":"Toy factors","factors":[{"root":str(x),"multiplicity":v} for x,v in zip(roots,mults)],"intervals":[{"id":"one","bounds":[str(a),str(b)]}]}
                    r=m.evaluate(json.dumps(o).encode());coeff=list(map(F,r["monic_coefficients"]));r0=r["intervals"][0]
                    for t in (F(-3),F(1,3),F(4)):
                        v=F(1)
                        for x,k in zip(roots,mults):v*=(t-x)**k
                        self.assertEqual(sum(y*t**j for j,y in enumerate(coeff)),v)
                    self.assertEqual(r0["distinct_interior"],sum(a<x<b for x in roots));self.assertEqual(r0["multiplicity_interior"],sum(k for x,k in zip(roots,mults) if a<x<b));self.assertEqual(r0["native_status"],"endpoint-held" if a in roots or b in roots else "checked");n+=1
        self.assertEqual(n,630)
    def test_bad(self):
        o=json.loads((H/"EXAMPLE.json").read_bytes())
        for v in (True,"1/9",99):
            o["factors"][0]["root"]=v
            with self.assertRaises(ValueError):m.evaluate(json.dumps(o).encode())
    def test_cli_bound(self):
        with tempfile.TemporaryDirectory() as d:
            src=H/"EXAMPLE.json";out=Path(d)/"p.zip";base=[sys.executable,"-B",str(H/"rootcards.py")]
            pin=subprocess.check_output(base+["build",str(src),str(out)],text=True).strip();self.assertEqual(out.read_bytes(),(H/"EXAMPLE-PACKET.zip").read_bytes());subprocess.check_call(base+["verify",str(src),str(out),pin]);out.write_bytes(out.read_bytes()+b"x")
            self.assertEqual(subprocess.run(base+["verify",str(src),str(out),hashlib.sha256(out.read_bytes()).hexdigest()],capture_output=True).returncode,2)
            blocked=Path(d)/"blocked.zip"
            with patch.object(m,"MAX_PACKET",32),patch.object(sys,"argv",["rootcards.py","build",str(src),str(blocked)]):self.assertEqual(m.main(),2)
            self.assertFalse(blocked.exists())
    def test_optimized_manifest_guards(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);copy=d/"copy";shutil.copytree(H,copy,ignore=shutil.ignore_patterns("__pycache__"));manifest=copy/"SHA256SUMS";original=manifest.read_bytes()
            def reject(tag):
                out=d/(tag+".zip");r=subprocess.run([sys.executable,"-OB",str(copy/"package.py"),str(out)],capture_output=True);self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
            manifest.unlink();reject("absent");manifest.mkdir();reject("directory");manifest.rmdir()
            outside=d/"exact";outside.write_bytes(original);manifest.symlink_to(outside);reject("symlink");manifest.unlink()
            manifest.write_bytes(b"".join(line for line in original.splitlines(keepends=True) if not line.endswith(b"  rootcards.py\n")));reject("omission")
            manifest.write_bytes(original);subprocess.check_call([sys.executable,"-OB",str(copy/"package.py"),str(d/"valid.zip")])
if __name__=="__main__":unittest.main()
