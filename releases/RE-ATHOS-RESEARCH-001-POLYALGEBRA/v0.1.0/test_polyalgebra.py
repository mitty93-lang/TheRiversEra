import unittest, tempfile, subprocess,sys,json,random
from fractions import Fraction as F
from pathlib import Path
import polyalgebra as p
import reference as r
class Test(unittest.TestCase):
    def test_reference(self):
        rng=random.Random(1729)
        count=0
        for i in range(120):
            a=[F(rng.randint(-6,6),rng.choice([1,2,3,4])) for _ in range(1+i%5)]
            b=[F(rng.randint(-6,6),rng.choice([1,2,3,4])) for _ in range(1+(i//5)%5)]
            cuts=[[],["1/3"],["1/4","1/2","3/4"]][i%3]
            raw=p.canonical({"schema":p.SCHEMA,"cases":[{"id":"case-oracle","left":list(map(str,a)),"right":list(map(str,b)),"cuts":cuts}]})
            row=p.analyze(raw)["cases"][0];ap,bp=r.power(a),r.power(b)
            self.assertEqual(r.pad(r.power(row["left_elevated"]),max(len(a),len(b))),r.pad(ap,max(len(a),len(b))))
            self.assertEqual(row["equal_polynomial"],not any(r.add(ap,bp,-1)))
            for name,truth in (("sum",r.add(ap,bp)),("difference",r.add(ap,bp,-1)),("product",r.product(ap,bp))):
                op=row["operations"][name];self.assertEqual(r.power(op["coefficients"]),truth);self.assertEqual(F(op["integral"]),r.integral(truth,F(0),F(1)))
                for piece in op["pieces"]:
                    lo,hi=map(F,piece["interval"]);self.assertEqual(F(piece["integral"]),r.integral(truth,lo,hi))
                    for t in (F(0),F(1,7),F(1,2),F(5,8),F(1)):
                        self.assertEqual(r.evaluate(r.power(piece["controls"]),t),r.evaluate(truth,lo+(hi-lo)*t));count+=1
                    self.assertEqual(F(piece["midpoint_value"]),r.evaluate(truth,(lo+hi)/2))
        self.assertEqual(count,4200)
    def test_examples(self):
        rows=p.analyze(Path("EXAMPLE.json").read_bytes())["cases"]
        self.assertTrue(rows[0]["equal_polynomial"]);self.assertEqual(rows[0]["operations"]["product"]["integral"],"1/3")
        self.assertFalse(rows[1]["equal_polynomial"]);self.assertEqual(rows[1]["operations"]["difference"]["integral"],"0")
        self.assertEqual(rows[2]["operations"]["product"]["integral"],"-4")
    def test_invalid(self):
        make=lambda **kwargs:p.canonical({"schema":p.SCHEMA,"cases":[dict(id="case-a",left=[1],right=[2],cuts=[],**kwargs)]})
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' '*32769):
            with self.assertRaises((ValueError,UnicodeError)):p.analyze(raw)
        for key,value in (("left",[True]),("right",[1.0]),("left",["1/0"]),("right",[21]),("cuts",["1/2","1/2"]),("cuts",[0]),("left",[])):
            obj=json.loads(make());obj["cases"][0][key]=value
            with self.assertRaises(ValueError):p.analyze(p.canonical(obj))
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            z=Path(d)/"report.json"
            def call(*args):return subprocess.run([sys.executable,"-B","polyalgebra.py",*map(str,args)],capture_output=True)
            rr=call("study","EXAMPLE.json",z);self.assertEqual(rr.returncode,0);pin=rr.stdout.decode().strip()
            self.assertEqual(call("study","EXAMPLE.json",z).returncode,2)
            self.assertEqual(call("verify",z,pin).returncode,0)
            self.assertEqual(call("show",z,pin).stdout,z.read_bytes())
            obj=json.loads(z.read_bytes());obj["cases"][0]["equal_polynomial"]=False;z.write_bytes(p.canonical(obj))
            self.assertEqual(call("verify",z,p.sha(z.read_bytes())).returncode,2)
            self.assertEqual(call("verify",z,pin).returncode,2)
if __name__=="__main__":unittest.main()
