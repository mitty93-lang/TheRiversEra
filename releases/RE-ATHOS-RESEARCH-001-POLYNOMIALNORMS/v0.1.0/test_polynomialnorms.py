import json,itertools,unittest,tempfile,subprocess,sys,hashlib,shutil
from fractions import Fraction as F
from pathlib import Path
from unittest.mock import patch
import polynomialnorms as m
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
    def test_example(self):
        r=m.evaluate((H/"EXAMPLE.json").read_bytes());self.assertEqual(r["polynomials"][0]["basis_coefficients"],["1/3","1","1"]);self.assertEqual(r["polynomials"][0]["integral_square_direct"],"1/5");self.assertEqual(r["polynomials"][1]["integral_square_direct"],"13/3")
    def test_independent(self):
        count=0
        for a,b in ((-2,1),(0,1),(1,3),(-1,1)):
            for c in itertools.product((-2,0,3),repeat=3):
                coeff=list(c)
                while len(coeff)>1 and not coeff[-1]:coeff.pop()
                raw=json.dumps({"schema":m.SCHEMA,"title":"Toy arithmetic","interval":[a,b],"polynomials":[{"id":"one","coefficients":coeff}]}).encode();r=m.evaluate(raw);v=r["polynomials"][0]
                basis=[list(map(F,z["coefficients"])) for z in r["native_basis"]];weights=list(map(F,v["basis_coefficients"]));norms=[F(z["integral_square"]) for z in r["native_basis"]]
                def independent(p,q):
                    z=[F(0)]*(len(p)+len(q)-1)
                    for i,x in enumerate(p):
                        for j,y in enumerate(q):z[i+j]+=x*y
                    primitive=lambda t:sum(F(x,j+1)*t**(j+1) for j,x in enumerate(z))
                    return primitive(F(b))-primitive(F(a))
                self.assertEqual(weights,[independent(coeff,q)/v for q,v in zip(basis,norms)]);self.assertEqual(F(v["integral_square_direct"]),independent(coeff,coeff));count+=1
        self.assertEqual(count,108)
    def test_bad(self):
        o=json.loads((H/"EXAMPLE.json").read_bytes())
        for bad in ([1,0],[True],[1,2,3,4,5,6,7,8]):
            o["polynomials"][0]["coefficients"]=bad
            with self.assertRaises(ValueError):m.evaluate(json.dumps(o).encode())
    def test_cli_bound(self):
        with tempfile.TemporaryDirectory() as d:
            src=H/"EXAMPLE.json";out=Path(d)/"p.zip";base=[sys.executable,"-B",str(H/"polynomialnorms.py")]
            pin=subprocess.check_output(base+["build",str(src),str(out)],text=True).strip();self.assertEqual(out.read_bytes(),(H/"EXAMPLE-PACKET.zip").read_bytes());subprocess.check_call(base+["verify",str(src),str(out),pin]);out.write_bytes(out.read_bytes()+b"x")
            self.assertEqual(subprocess.run(base+["verify",str(src),str(out),hashlib.sha256(out.read_bytes()).hexdigest()],capture_output=True).returncode,2)
            blocked=Path(d)/"blocked.zip"
            with patch.object(m,"MAX_PACKET",32),patch.object(sys,"argv",["polynomialnorms.py","build",str(src),str(blocked)]):self.assertEqual(m.main(),2)
            self.assertFalse(blocked.exists())
    def test_optimized_manifest_guards(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);copy=d/"copy";shutil.copytree(H,copy,ignore=shutil.ignore_patterns("__pycache__"));manifest=copy/"SHA256SUMS";original=manifest.read_bytes()
            def reject(tag):
                out=d/(tag+".zip");r=subprocess.run([sys.executable,"-OB",str(copy/"package.py"),str(out)],capture_output=True);self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
            manifest.unlink();reject("absent");manifest.mkdir();reject("directory");manifest.rmdir()
            outside=d/"exact";outside.write_bytes(original);manifest.symlink_to(outside);reject("symlink");manifest.unlink()
            manifest.write_bytes(b"".join(line for line in original.splitlines(keepends=True) if not line.endswith(b"  polynomialnorms.py\n")));reject("omission")
            manifest.write_bytes(original);subprocess.check_call([sys.executable,"-OB",str(copy/"package.py"),str(d/"valid.zip")])
if __name__=="__main__":unittest.main()
