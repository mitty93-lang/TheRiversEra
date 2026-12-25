import json,itertools,unittest,tempfile,subprocess,sys,hashlib,shutil,math
from pathlib import Path
from fractions import Fraction as F
from unittest.mock import patch
import percentilecards as m
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
    def test_example(self):
        r=m.evaluate((H/"EXAMPLE.json").read_bytes());q=r["results"][1]["methods"];self.assertEqual([q[k]["result"] for k in ("type_1","type_7","type_8")],["0","15/2","25/6"])
    def test_independent(self):
        count=0
        for size in (1,2,3,4):
            for vals in itertools.product((-2,0,3),repeat=size):
                ps=["0","0.1","0.25","0.5","0.75","0.9","1"]
                o={"schema":m.SCHEMA,"title":"Toy cards","cards":[{"id":"x"+str(i),"value":str(v)} for i,v in enumerate(vals)],"probabilities":ps}
                r=m.evaluate(json.dumps(o).encode());ordered=sorted(vals)
                for row,p_ in zip(r["results"],ps):
                    p=F(p_)
                    # Independent coordinate-grid interpolation on per-method knot probabilities.
                    def locate(knots):
                        if p<=knots[0]:return F(ordered[0])
                        if p>=knots[-1]:return F(ordered[-1])
                        for i,(a,b) in enumerate(zip(knots,knots[1:])):
                            if a<=p<=b:return F(ordered[i])+(p-a)/(b-a)*(ordered[i+1]-ordered[i])
                    v1=ordered[max(0,math.ceil(size*p)-1)]
                    v7=F(ordered[0]) if size==1 else locate([F(i,size-1) for i in range(size)])
                    v8=locate([(F(i)-F(1,3))/(size+F(1,3)) for i in range(1,size+1)])
                    self.assertEqual([F(row["methods"][k]["result"]) for k in ("type_1","type_7","type_8")],[v1,v7,v8]);count+=3
        self.assertEqual(count,2520)
    def test_invalid(self):
        o=json.loads((H/"EXAMPLE.json").read_bytes());o["probabilities"]=["0.5","0.50"]
        with self.assertRaises(ValueError):m.evaluate(json.dumps(o).encode())
    def test_cli_bound(self):
        with tempfile.TemporaryDirectory() as d:
            src=H/"EXAMPLE.json";out=Path(d)/"p.zip";base=[sys.executable,"-B",str(H/"percentilecards.py")]
            pin=subprocess.check_output(base+["build",str(src),str(out)],text=True).strip();self.assertEqual(out.read_bytes(),(H/"EXAMPLE-PACKET.zip").read_bytes());subprocess.check_call(base+["verify",str(src),str(out),pin]);out.write_bytes(out.read_bytes()+b"x")
            self.assertEqual(subprocess.run(base+["verify",str(src),str(out),hashlib.sha256(out.read_bytes()).hexdigest()],capture_output=True).returncode,2)
            blocked=Path(d)/"blocked.zip"
            with patch.object(m,"MAX_PACKET",32),patch.object(sys,"argv",["percentilecards.py","build",str(src),str(blocked)]):self.assertEqual(m.main(),2)
            self.assertFalse(blocked.exists())
    def test_optimized_manifest_guards(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);copy=d/"copy";shutil.copytree(H,copy,ignore=shutil.ignore_patterns("__pycache__"));manifest=copy/"SHA256SUMS";original=manifest.read_bytes()
            def reject(tag):
                out=d/(tag+".zip");r=subprocess.run([sys.executable,"-OB",str(copy/"package.py"),str(out)],capture_output=True);self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
            manifest.unlink();reject("absent");manifest.mkdir();reject("directory");manifest.rmdir()
            outside=d/"exact";outside.write_bytes(original);manifest.symlink_to(outside);reject("symlink");manifest.unlink()
            manifest.write_bytes(b"".join(line for line in original.splitlines(keepends=True) if not line.endswith(b"  percentilecards.py\n")));reject("omission")
            manifest.write_bytes(original);subprocess.check_call([sys.executable,"-OB",str(copy/"package.py"),str(d/"valid.zip")])
if __name__=="__main__":unittest.main()
