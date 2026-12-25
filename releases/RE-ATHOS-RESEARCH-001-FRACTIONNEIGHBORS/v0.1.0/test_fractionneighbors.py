import json,unittest,itertools,tempfile,subprocess,sys,hashlib
from pathlib import Path
from fractions import Fraction as F
from unittest.mock import patch
import fractionneighbors as m
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
    def test_example(self):
        r=m.evaluate((H/"EXAMPLE.json").read_bytes())["transitions"]
        self.assertEqual([v["inserted_count"] for v in r],[2,2,4])
        self.assertEqual(r[0]["new_sequence"],["0","1/3","1/2","2/3","1"])
    def test_independent_refinement(self):
        def seq(n):return sorted({F(p,q) for q in range(1,n+1) for p in range(q+1)})
        count=0
        for n in range(1,41):
            r=m.evaluate(json.dumps({"schema":m.SCHEMA,"title":"Abstract fractions","orders":[n]}).encode())["transitions"][0]
            a,b=seq(n),seq(n+1)
            self.assertEqual(list(map(F,r["old_sequence"])),a);self.assertEqual(list(map(F,r["new_sequence"])),b)
            for q,left,right in zip(r["gaps"],a,a[1:]):
                hits=[x for x in b if left<x<right]
                self.assertEqual(hits,[] if q["inserted"] is None else [F(q["inserted"])])
                count+=1
        self.assertEqual(count,sum(len(seq(n))-1 for n in range(1,41)))
    def test_invalid(self):
        for bad in ([0],[41],[True],[1,1],[]):
            with self.assertRaises(ValueError):m.evaluate(json.dumps({"schema":m.SCHEMA,"title":"Fiction","orders":bad}).encode())
    def test_cli_and_limit(self):
        with tempfile.TemporaryDirectory() as d:
            src=H/"EXAMPLE.json";out=Path(d)/"p.zip";base=[sys.executable,"-B",str(H/"fractionneighbors.py")]
            pin=subprocess.check_output(base+["build",str(src),str(out)],text=True).strip();self.assertEqual(out.read_bytes(),(H/"EXAMPLE-PACKET.zip").read_bytes())
            subprocess.check_call(base+["verify",str(src),str(out),pin]);out.write_bytes(out.read_bytes()+b"x")
            self.assertEqual(subprocess.run(base+["verify",str(src),str(out),hashlib.sha256(out.read_bytes()).hexdigest()],capture_output=True).returncode,2)
            blocked=Path(d)/"blocked.zip"
            with patch.object(m,"MAX_PACKET",32),patch.object(sys,"argv",["fractionneighbors.py","build",str(src),str(blocked)]):self.assertEqual(m.main(),2)
            self.assertFalse(blocked.exists())
if __name__=="__main__":unittest.main()
