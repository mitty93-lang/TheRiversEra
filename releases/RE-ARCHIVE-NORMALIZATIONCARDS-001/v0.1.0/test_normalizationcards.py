import json,itertools,unittest,tempfile,subprocess,sys,hashlib,shutil
from pathlib import Path
from unittest.mock import patch
import normalizationcards as m
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
    def test_example(self):
        r=m.evaluate((H/"EXAMPLE.json").read_bytes());self.assertEqual(r["pair_counts"],{"exact":1,"canonical-only":3,"distinct":11})
        self.assertEqual(r["cards"][1]["literal_codepoints"],["U+0065","U+0301"]);self.assertEqual(r["cards"][1]["nfc_codepoints"],["U+00E9"])
    def test_independent_literal_cases(self):
        # Expected canonical texts hand-authored from well-known standard composition examples.
        cases=[("é","é"),("e\u0301","é"),("Å","Å"),("A\u030a","Å"),("ñ","ñ"),("n\u0303","ñ"),("가","가"),("\u1100\u1161","가"),("z","z"),("D\u0307\u0323","Ḍ\u0307"),("D\u0323\u0307","Ḍ\u0307")]
        raw=json.dumps({"schema":m.SCHEMA,"title":"Invented letter cards","cards":[{"id":"x"+str(i),"text":v} for i,(v,_) in enumerate(cases)]}).encode();r=m.evaluate(raw)
        for row,(v,w) in zip(r["cards"],cases):
            self.assertEqual(row["nfc"],w);self.assertEqual(row["literal_utf8_bytes"],len(v.encode()));self.assertEqual(row["nfc_utf8_bytes"],len(w.encode()))
        want=[]
        for i,j in itertools.combinations(range(len(cases)),2):
            a,b=cases[i],cases[j];want.append("exact" if a[0]==b[0] else "canonical-only" if a[1]==b[1] else "distinct")
        self.assertEqual([x["relation"] for x in r["pairs"]],want);self.assertEqual(len(want),55)
    def test_invalid(self):
        o=json.loads((H/"EXAMPLE.json").read_bytes());o["cards"][0]["text"]="a/b"
        with self.assertRaises(ValueError):m.evaluate(json.dumps(o).encode())
    def test_cli_bound(self):
        with tempfile.TemporaryDirectory() as d:
            src=H/"EXAMPLE.json";out=Path(d)/"p.zip";base=[sys.executable,"-B",str(H/"normalizationcards.py")]
            pin=subprocess.check_output(base+["build",str(src),str(out)],text=True).strip();self.assertEqual(out.read_bytes(),(H/"EXAMPLE-PACKET.zip").read_bytes());subprocess.check_call(base+["verify",str(src),str(out),pin]);out.write_bytes(out.read_bytes()+b"x")
            self.assertEqual(subprocess.run(base+["verify",str(src),str(out),hashlib.sha256(out.read_bytes()).hexdigest()],capture_output=True).returncode,2)
            blocked=Path(d)/"blocked.zip"
            with patch.object(m,"MAX_PACKET",32),patch.object(sys,"argv",["normalizationcards.py","build",str(src),str(blocked)]):self.assertEqual(m.main(),2)
            self.assertFalse(blocked.exists())
    def test_optimized_manifest_guards(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);copy=d/"copy";shutil.copytree(H,copy,ignore=shutil.ignore_patterns("__pycache__"));manifest=copy/"SHA256SUMS";original=manifest.read_bytes()
            def reject(tag):
                out=d/(tag+".zip");r=subprocess.run([sys.executable,"-OB",str(copy/"package.py"),str(out)],capture_output=True);self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
            manifest.unlink();reject("absent");manifest.mkdir();reject("directory");manifest.rmdir()
            outside=d/"exact";outside.write_bytes(original);manifest.symlink_to(outside);reject("symlink");manifest.unlink()
            manifest.write_bytes(b"".join(line for line in original.splitlines(keepends=True) if not line.endswith(b"  normalizationcards.py\n")));reject("omission")
            manifest.write_bytes(original);subprocess.check_call([sys.executable,"-OB",str(copy/"package.py"),str(d/"valid.zip")])
if __name__=="__main__":unittest.main()
