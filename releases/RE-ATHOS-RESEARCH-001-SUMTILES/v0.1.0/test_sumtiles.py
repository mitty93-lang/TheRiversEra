import collections,itertools,json,unittest,tempfile,subprocess,sys,hashlib,shutil
from fractions import Fraction as F
from pathlib import Path
from unittest.mock import patch
import sumtiles as m
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
    def test_example(self):
        r=m.evaluate((H/"EXAMPLE.json").read_bytes());self.assertEqual(r["total_labeled_tuples"],12)
        self.assertEqual(sum(x["tuple_count"] for x in r["distribution"]),12)
        self.assertEqual(r["native"]["mean"],"5/6");self.assertEqual(r["native"]["variance"],"77/36")
    def test_independent_counts(self):
        n=0
        for a,b,c in itertools.product(itertools.product((-1,0,1),repeat=2),itertools.product((-1,0,1),repeat=2),((-2,),(1,2))):
            vals=(a,b,c);piles=[{"id":"p"+str(i),"tiles":[{"id":"t"+str(j),"value":v} for j,v in enumerate(x)]} for i,x in enumerate(vals)]
            src=json.dumps({"schema":m.SCHEMA,"title":"Toy sums","piles":piles}).encode();r=m.evaluate(src)
            expected=collections.Counter()
            for x in a:
                for y in b:
                    for z in c:expected[x+y+z]+=1
            self.assertEqual({x["sum"]:x["tuple_count"] for x in r["distribution"]},expected)
            total=sum(expected.values());self.assertEqual(r["total_labeled_tuples"],total)
            for x in r["distribution"]:self.assertEqual(F(x["fraction"]),F(expected[x["sum"]],total))
            n+=1
        self.assertEqual(n,162)
    def test_invalid(self):
        o=json.loads((H/"EXAMPLE.json").read_bytes());o["piles"][0]["tiles"][0]["value"]=True
        with self.assertRaises(ValueError):m.evaluate(json.dumps(o).encode())
    def test_cli_bound(self):
        with tempfile.TemporaryDirectory() as d:
            src=H/"EXAMPLE.json";out=Path(d)/"p.zip";base=[sys.executable,"-B",str(H/"sumtiles.py")]
            pin=subprocess.check_output(base+["build",str(src),str(out)],text=True).strip();self.assertEqual(out.read_bytes(),(H/"EXAMPLE-PACKET.zip").read_bytes());subprocess.check_call(base+["verify",str(src),str(out),pin]);out.write_bytes(out.read_bytes()+b"x")
            self.assertEqual(subprocess.run(base+["verify",str(src),str(out),hashlib.sha256(out.read_bytes()).hexdigest()],capture_output=True).returncode,2)
            blocked=Path(d)/"blocked.zip"
            with patch.object(m,"MAX_PACKET",32),patch.object(sys,"argv",["sumtiles.py","build",str(src),str(blocked)]):self.assertEqual(m.main(),2)
            self.assertFalse(blocked.exists())
    def test_optimized_manifest_guards(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);copy=d/"copy";shutil.copytree(H,copy,ignore=shutil.ignore_patterns("__pycache__"));manifest=copy/"SHA256SUMS";original=manifest.read_bytes()
            def reject(tag):
                out=d/(tag+".zip");r=subprocess.run([sys.executable,"-OB",str(copy/"package.py"),str(out)],capture_output=True);self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
            manifest.unlink();reject("absent");manifest.mkdir();reject("directory");manifest.rmdir()
            outside=d/"exact";outside.write_bytes(original);manifest.symlink_to(outside);reject("symlink");manifest.unlink()
            manifest.write_bytes(b"".join(line for line in original.splitlines(keepends=True) if not line.endswith(b"  sumtiles.py\n")));reject("omission")
            manifest.write_bytes(original);subprocess.check_call([sys.executable,"-OB",str(copy/"package.py"),str(d/"valid.zip")])
if __name__=="__main__":unittest.main()
