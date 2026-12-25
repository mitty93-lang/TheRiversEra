import json,tempfile,subprocess,sys,zipfile,io
from itertools import product,combinations
from fractions import Fraction as F
from pathlib import Path
from unittest import TestCase,mock
from centershift import evaluate,bundle,sha
class CenterTests(TestCase):
    def test_exact_native_fragment(self):
        p=Path("upstream/center-fragment.txt").read_bytes()
        self.assertEqual(sha(p),"dfed769854b2998e5c7788f7a0487156c2f06f52cbc538adfbd1a6d1d9899572")
        self.assertIn(p,Path("centershift.py").read_bytes())
        self.assertEqual({p.name for p in Path("upstream").iterdir()},{"LICENSE","NOTICE","center-fragment.txt"})
    def test_independent_pairwise_variance(self):
        count=0
        for vals,m,b in product(product((-2,-1,0,1,2),repeat=3),(-2,0,3),(-3,0,2)):
            o={"schema":"rivers.centershift.lesson.v1","title":"Invented","cases":[{"id":"x","values":list(vals),"scale":m,"shift":b}]}
            r=evaluate(json.dumps(o).encode())["cases"][0]
            for key,data in (("before",list(map(F,vals))),("after",[F(m*x+b)for x in vals])):
                n=len(data);mean=sum(data)/n
                # Independent sample-variance identity from pairwise differences
                v=sum((a-b)**2 for a,b in combinations(data,2))/(n*(n-1))
                a=r[key];self.assertEqual(F(a["mean"]),mean);self.assertEqual(F(a["sample_variance"]),v)
                self.assertEqual(F(a["sum_squared_deviations"]),v*(n-1))
                self.assertEqual(list(map(F,a["centered"])),[x-mean for x in data]);count+=1
        self.assertEqual(count,2250)
    def test_example_plain(self):
        raw=Path("EXAMPLE.json").read_bytes();r=evaluate(raw)
        self.assertEqual(r["cases"][0]["after"]["sample_variance"],"9")
        self.assertEqual(r["cases"][1]["after"]["sample_variance"],"13/3")
        self.assertEqual(r["cases"][2]["after"]["sample_variance"],"0")
        self.assertEqual(bundle(raw),Path("EXAMPLE-PACKET.zip").read_bytes())
        with zipfile.ZipFile(io.BytesIO(bundle(raw))) as z:
            self.assertEqual(set(z.namelist()),{"manifest.json","worksheet.txt","answer-key.txt","lesson.json","report.json"})
            self.assertNotIn(b"sample_variance",z.read("worksheet.txt"));self.assertIn(b"sample_variance",z.read("answer-key.txt"))
    def test_invalid(self):
        o=json.loads(Path("EXAMPLE.json").read_bytes())
        for bad in (True,9,-9,"1/0",1.5,None):
            o["cases"][0]["scale"]=bad
            with self.assertRaises(ValueError):evaluate(json.dumps(o).encode())
        with self.assertRaises(ValueError):evaluate(b'{"schema":1,"schema":2}')
    def test_actual_replay_and_limit(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"out.zip";raw=Path("EXAMPLE.json").read_bytes()
            run=lambda *a:subprocess.run([sys.executable,"-OB","centershift.py",*a],capture_output=True)
            self.assertEqual(run("build","EXAMPLE.json",str(p)).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),sha(p.read_bytes())).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),"0"*64).returncode,2)
            with mock.patch("centershift.MAX_PACKET",16):
                with self.assertRaises(ValueError):bundle(raw)
