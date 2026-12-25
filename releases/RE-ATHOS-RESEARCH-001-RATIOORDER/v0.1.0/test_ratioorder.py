import json,itertools,unittest,tempfile,subprocess,sys,hashlib,shutil
from fractions import Fraction as F
from pathlib import Path
from unittest.mock import patch
import ratioorder as m
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
    def test_example(self):
        r=m.evaluate((H/"EXAMPLE.json").read_bytes())["cases"];self.assertEqual(r[0]["base_ratio"],"4/3");self.assertEqual(r[1]["base_ratio"],"2")
        self.assertEqual(r[0]["distinct_ratio_count"],6);self.assertEqual(r[1]["distinct_ratio_count"],3)
        self.assertEqual([x["count"] for x in r[1]["groups"]],[8,8,8])
    def test_independent_finite_orders(self):
        count=0
        for q in itertools.combinations(range(-4,5),4):
            a=m.evaluate(json.dumps({"schema":m.SCHEMA,"title":"Toy quartet","cases":[{"id":"one","points":list(q)}]}).encode())["cases"][0]
            observed={order:F(g["ratio"]) for g in a["groups"] for order in g["orders"]}
            for order in itertools.permutations(range(4)):
                w,x,y,z=[q[i] for i in order];r=F((w-y)*(x-z),(w-z)*(x-y));self.assertEqual(observed["".join("abcd"[i] for i in order)],r);count+=1
        self.assertEqual(count,3024)
    def test_invalid(self):
        for q in ([0,1,2,2],[0,1,True,2],[0,1,2],[0,1,"inf","inf"]):
            with self.assertRaises(ValueError):m.evaluate(json.dumps({"schema":m.SCHEMA,"title":"Toy quartet","cases":[{"id":"one","points":q}]}).encode())
    def test_cli_bound(self):
        with tempfile.TemporaryDirectory() as d:
            src=H/"EXAMPLE.json";out=Path(d)/"p.zip";base=[sys.executable,"-B",str(H/"ratioorder.py")]
            pin=subprocess.check_output(base+["build",str(src),str(out)],text=True).strip();self.assertEqual(out.read_bytes(),(H/"EXAMPLE-PACKET.zip").read_bytes())
            subprocess.check_call(base+["verify",str(src),str(out),pin]);out.write_bytes(out.read_bytes()+b"x")
            self.assertEqual(subprocess.run(base+["verify",str(src),str(out),hashlib.sha256(out.read_bytes()).hexdigest()],capture_output=True).returncode,2)
            blocked=Path(d)/"blocked.zip"
            with patch.object(m,"MAX_PACKET",32),patch.object(sys,"argv",["ratioorder.py","build",str(src),str(blocked)]):self.assertEqual(m.main(),2)
            self.assertFalse(blocked.exists())
    def test_optimized_manifest_file_guards(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);copy=d/"copy";shutil.copytree(H,copy,ignore=shutil.ignore_patterns("__pycache__"));manifest=copy/"SHA256SUMS";original=manifest.read_bytes()
            def reject(tag):
                out=d/(tag+".zip");r=subprocess.run([sys.executable,"-OB",str(copy/"package.py"),str(out)],capture_output=True);self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
            manifest.unlink();reject("absent")
            manifest.mkdir();reject("directory");manifest.rmdir()
            outside=d/"exact-manifest";outside.write_bytes(original);manifest.symlink_to(outside);reject("symlink");manifest.unlink()
            manifest.write_bytes(b"".join(line for line in original.splitlines(keepends=True) if not line.endswith(b"  ratioorder.py\n")));reject("omission")
            manifest.write_bytes(original);out=d/"valid.zip";subprocess.check_call([sys.executable,"-OB",str(copy/"package.py"),str(out)])
if __name__=="__main__":unittest.main()
