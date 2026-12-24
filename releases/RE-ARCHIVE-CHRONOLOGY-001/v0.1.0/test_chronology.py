import unittest,tempfile,subprocess,sys,itertools
from pathlib import Path
from chronology import *
from reference import days,outcomes
class Test(unittest.TestCase):
    def test_exhaustive(self):
        texts=["2023","2024","2025","2023-02","2024-02","2025-01","2024-01","2024-12","2024-02-01","2024-02-29","2024-03-01","2024-12-31","2023-12-31","2025-01-01","2024-06","2024-06-15"]
        count=0;paths=0
        for a,b in itertools.product(texts,repeat=2):
            da,db=days(a),days(b);expected=outcomes(da,db)
            bounds=lambda d:tuple(date.fromisoformat(x) for x in audit([d])["records"][0]["possible"])
            r=relations(bounds(a),bounds(b));self.assertEqual(set(r),expected)
            for name,(x,y) in r.items():
                x,y=date.fromisoformat(x),date.fromisoformat(y);self.assertIn(x,da);self.assertIn(y,db)
                self.assertEqual(name,"before" if x<y else "after" if x>y else "same")
            count+=1;paths+=len(da)*len(db)
        self.assertEqual(count,256);self.assertEqual(paths,1646089)
    def test_example(self):
        r=analyze(Path("EXAMPLE.json").read_bytes())
        self.assertEqual([x["status"] for x in r["claims"]],["possible but not required","required by dates","excluded by dates","excluded by dates"])
        self.assertEqual(r["reading_layers"],[["item-first","item-second","item-third"],["item-fourth"]])
        self.assertEqual(len(r["definite_before_edges"]),3)
    def test_invalid(self):
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' '*65537):
            with self.assertRaises(ValueError):analyze(raw)
        for key,v in (("date","2023-02-29"),("date","2024/2025"),("date","2024?"),("date","0000"),("id","item-second"),("title","bad\u001b")):
            obj=json.loads(Path("EXAMPLE.json").read_bytes());obj["records"][0][key]=v
            with self.assertRaises(ValueError):analyze(canonical(obj))
        obj=json.loads(Path("EXAMPLE.json").read_bytes());obj["claims"][0]["right"]="item-first"
        with self.assertRaises(ValueError):analyze(canonical(obj))
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"record.json"
            def call(*a):return subprocess.run([sys.executable,"-B","chronology.py",*map(str,a)],capture_output=True)
            r=call("study","EXAMPLE.json",out);self.assertEqual(r.returncode,0,r.stderr);pin=r.stdout.decode().strip()
            self.assertEqual(call("study","EXAMPLE.json",out).returncode,2)
            self.assertEqual(call("verify",out,pin).returncode,0)
            obj=json.loads(out.read_bytes());obj["claims"][0]["status"]="required by dates";out.write_bytes(canonical(obj))
            self.assertEqual(call("verify",out,sha(out.read_bytes())).returncode,2)
    def test_optimized_package_omission(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"broken.zip";code="import package; package.NAMES=tuple(x for x in package.NAMES if x!='chronology.py'); package.build(__import__('pathlib').Path("+repr(str(out))+"))"
            r=subprocess.run([sys.executable,"-OB","-c",code],capture_output=True)
            self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
if __name__=="__main__":unittest.main()
