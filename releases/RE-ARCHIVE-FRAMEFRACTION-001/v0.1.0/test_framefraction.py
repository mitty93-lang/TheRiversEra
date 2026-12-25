import json,tempfile,subprocess,sys,zipfile,io
from itertools import product
from fractions import Fraction
from pathlib import Path
from unittest import TestCase,mock
from framefraction import evaluate,bundle,sha
class FrameTests(TestCase):
    def test_native_fragment(self):
        p=Path("upstream/frame-fragment.txt").read_bytes()
        self.assertEqual(sha(p),"0406fb6db4a19f05ddfe382d41bb4f55f47c183a35a1499531ad64ba3b1d4418")
        self.assertTrue(all(line in Path("framefraction.py").read_bytes()for line in p.splitlines()))
        self.assertEqual({p.name for p in Path("upstream").iterdir()},{"LICENSE","NOTICE","frame-fragment.txt"})
    def test_independent_repeated_subtraction(self):
        count=0
        for t,w,r in product(range(41),range(1,9),(1,2,3,7,20)):
            o={"schema":"rivers.framefraction.lesson.v1","title":"Invented","cases":[{"id":"x","tokens":t,"width":w,"rate":r}]}
            got=evaluate(json.dumps(o).encode())["cases"][0]
            q=0;remaining=t
            while remaining>=w:remaining-=w;q+=1
            self.assertEqual(got["complete_groups"],q);self.assertEqual(got["leftover"],remaining)
            self.assertEqual(got["status"],"complete" if not remaining else "incomplete")
            self.assertEqual(got["interval_exact"],str(sum((Fraction(1,r)for _ in range(q)),Fraction(0))) if not remaining else None);count+=1
        self.assertEqual(count,1640)
    def test_example_plain(self):
        raw=Path("EXAMPLE.json").read_bytes();r=evaluate(raw)
        self.assertEqual([x["interval_exact"]for x in r["cases"]],["6/5",None,"0","5/12"])
        self.assertEqual(bundle(raw),Path("EXAMPLE-PACKET.zip").read_bytes())
        with zipfile.ZipFile(io.BytesIO(bundle(raw))) as z:
            self.assertEqual(set(z.namelist()),{"manifest.json","worksheet.txt","answer-key.txt","lesson.json","report.json"})
            self.assertNotIn(b"6/5",z.read("worksheet.txt"));self.assertIn(b"6/5",z.read("answer-key.txt"))
    def test_invalid(self):
        x=json.loads(Path("EXAMPLE.json").read_bytes())
        for bad in (True,0,13,-1,1.5,None):
            x["cases"][0]["width"]=bad
            with self.assertRaises(ValueError):evaluate(json.dumps(x).encode())
        with self.assertRaises(ValueError):evaluate(b'{"schema":1,"schema":2}')
    def test_actual_replay_and_limit(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"out.zip";raw=Path("EXAMPLE.json").read_bytes()
            run=lambda *a:subprocess.run([sys.executable,"-OB","framefraction.py",*a],capture_output=True)
            self.assertEqual(run("build","EXAMPLE.json",str(p)).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),sha(p.read_bytes())).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),"0"*64).returncode,2)
            with mock.patch("framefraction.MAX_PACKET",16):
                with self.assertRaises(ValueError):bundle(raw)
