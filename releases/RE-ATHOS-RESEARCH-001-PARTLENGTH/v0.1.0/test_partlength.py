from itertools import product
from pathlib import Path
from unittest import TestCase,mock
import json,tempfile,subprocess,sys
from partlength import profile,bundle,evaluate,sha,read
class StudioTests(TestCase):
    def test_independent_multiplicity_oracle(self):
        cases=0
        for n in range(19):
            for p in ([1,2,3],[2,3,5],[1,4,7],[2,8],[3,5,6],[1,2,4,8]):
                for d in (False,True):
                    counts=[0]*(n+1)
                    for m in product(*(range(2 if d else n//x+1) for x in p)):
                        if sum(a*b for a,b in zip(m,p))==n:counts[sum(m)]+=1
                    self.assertEqual(profile(n,p,d)["counts_by_length"],counts)
                    cases+=1
        self.assertEqual(cases,228)
    def test_examples(self):
        r=evaluate(Path("EXAMPLE.json").read_bytes())
        self.assertEqual(r["cases"][0]["modes"][0]["counts_by_length"],[0,0,1,2,2,1,1])
        self.assertEqual(r["cases"][0]["modes"][1]["counts_by_length"],[0,0,0,1,0,0,0])
        self.assertEqual(r["cases"][2]["modes"][0]["counts_by_length"],[1])
        self.assertEqual(r["cases"][3]["modes"][1]["nonzero_lengths"],[])
    def test_packet_and_plain(self):
        import zipfile,io
        raw=Path("EXAMPLE.json").read_bytes()
        self.assertEqual(bundle(raw),Path("EXAMPLE-PACKET.zip").read_bytes())
        with zipfile.ZipFile(io.BytesIO(bundle(raw))) as z:
            self.assertEqual(set(z.namelist()),{"manifest.json","worksheet.txt","answer-key.txt","lesson.json","report.json"})
            self.assertNotIn(b"counts_by_length",z.read("worksheet.txt"))
    def test_invalid(self):
        x=json.loads(Path("EXAMPLE.json").read_bytes())
        for bad in (True,-1,41,1.0):
            x["cases"][0]["total"]=bad
            with self.assertRaises(ValueError):evaluate(json.dumps(x).encode())
        with self.assertRaises(ValueError):evaluate(b'{"schema":1,"schema":2}')
    def test_actual_replay_and_limit(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"out.zip"; raw=Path("EXAMPLE.json").read_bytes()
            run=lambda *a:subprocess.run([sys.executable,"-B","partlength.py",*a],capture_output=True)
            self.assertEqual(run("build","EXAMPLE.json",str(p)).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),sha(p.read_bytes())).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),"0"*64).returncode,2)
            with mock.patch("partlength.MAX_PACKET",16):
                with self.assertRaises(ValueError):bundle(raw)
