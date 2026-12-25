import itertools,unittest,json,subprocess,sys,tempfile,hashlib
from pathlib import Path
from fractions import Fraction as F
from unittest.mock import patch
import mediantrace as m
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
    def test_example(self):
        r=m.evaluate((H/"EXAMPLE.json").read_bytes());self.assertEqual(r["parent"]["minimizer_interval"],["4","6"])
        self.assertEqual([s["slope"] for s in r["segments"]],["-2","0"])
        self.assertEqual([p["loss"] for p in r["probes"]],["24","16","12","8","8","8","16","384"])
    def test_independent_reference(self):
        n=0
        for vs in itertools.product((-2,0,3),repeat=3):
            for ws in itertools.product((0,1,2),repeat=3):
                if not any(ws):continue
                o={"schema":m.SCHEMA,"title":"Invented line","tiles":[{"id":"x"+str(i),"value":x,"weight":w} for i,(x,w) in enumerate(zip(vs,ws))],"probes":[-3,-2,-1,0,1,2,3,4]}
                r=m.evaluate(json.dumps(o).encode());f=lambda a:sum(w*abs(x-a) for x,w in zip(vs,ws))
                best=min(f(F(i,2)) for i in range(-6,9));self.assertEqual(F(r["parent"]["minimum_total_loss"]),best)
                for q in r["probes"]:
                    p=F(q["point"]);eps=F(1,4)
                    self.assertEqual(F(q["loss"]),f(p));self.assertEqual(F(q["left_slope"]),(f(p)-f(p-eps))/eps);self.assertEqual(F(q["right_slope"]),(f(p+eps)-f(p))/eps)
                n+=1
        self.assertEqual(n,702)
    def test_invalid(self):
        for bad in (-1,True,0):
            o=json.loads((H/"EXAMPLE.json").read_bytes())
            for t in o["tiles"]:t["weight"]=bad
            with self.assertRaises(ValueError):m.evaluate(json.dumps(o).encode())
    def test_cli_and_bound(self):
        with tempfile.TemporaryDirectory() as d:
            src=H/"EXAMPLE.json";out=Path(d)/"p.zip";base=[sys.executable,"-B",str(H/"mediantrace.py")]
            pin=subprocess.check_output(base+["build",str(src),str(out)],text=True).strip();self.assertEqual(out.read_bytes(),(H/"EXAMPLE-PACKET.zip").read_bytes())
            subprocess.check_call(base+["verify",str(src),str(out),pin]);out.write_bytes(out.read_bytes()+b"x")
            self.assertEqual(subprocess.run(base+["verify",str(src),str(out),hashlib.sha256(out.read_bytes()).hexdigest()],capture_output=True).returncode,2)
            blocked=Path(d)/"blocked.zip"
            with patch.object(m,"MAX_PACKET",32),patch.object(sys,"argv",["mediantrace.py","build",str(src),str(blocked)]):self.assertEqual(m.main(),2)
            self.assertFalse(blocked.exists())
if __name__=="__main__":unittest.main()
