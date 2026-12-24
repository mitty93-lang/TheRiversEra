import json,subprocess,sys,tempfile,unittest
from pathlib import Path
from fractions import Fraction as F
from studio import analyze
class Studio(unittest.TestCase):
 def test_native_complete(self):
    with tempfile.TemporaryDirectory() as t:
      p=Path(t)/"study";script=str(Path(__file__).with_name("studio.py"));data=str(Path(__file__).with_name("lesson.csv"))
      def run(cmd):return subprocess.run([sys.executable,script,cmd,data,str(p)],capture_output=True)
      self.assertEqual(run("study").returncode,0)
      d=json.loads((p/"study.json").read_text());a,b=d["series"]
      self.assertEqual(a["native"]["least_squares"]["slope"],"43/5")
      self.assertEqual(a["native"]["median_slope"]["slope"],"2")
      self.assertEqual(a["leave_one_out"][4]["least_squares_slope_change"],"-33/5")
      self.assertEqual(b["native"]["least_squares"]["slope"],"2")
      self.assertTrue(all(x["least_squares_residual"]=="0" for x in b["observations"]))
      self.assertIn(b"<svg",(p/"report.html").read_bytes())
      self.assertEqual(run("verify").returncode,0)
      self.assertEqual(run("study").returncode,2)
      (p/"report.html").write_text("altered")
      self.assertEqual(run("verify").returncode,2)
 def test_undefined(self):
    r=analyze(b"series,x,y\na,0,1\na,0,2\na,1,3\n")
    self.assertEqual(r["series"][0]["leave_one_out"][2]["status"],"undefined")
 def test_invalid(self):
    for raw in (b"x,y\n1,2\n",b"series,x,y\na,1,0\na,1,2\na,1,3\n",b"series,x,y\n<script>,0,1\n"):
      with self.assertRaises(ValueError):analyze(raw)
 def test_exact_lines(self):
    for slope in range(-3,4):
      for intercept in range(-3,4):
        raw=("series,x,y\n"+"".join(f"a,{i},{slope*i+intercept}\n" for i in range(5))).encode()
        d=analyze(raw)["series"][0]
        for m in ("least_squares","median_slope"):
          self.assertEqual(F(d["native"][m]["slope"]),slope)
          self.assertEqual(F(d["native"][m]["intercept"]),intercept)
          self.assertTrue(all(x[m+"_slope_change"]=="0" for x in d["leave_one_out"]))

 def test_csv_newlines(self):
    for sep in (b"\n",b"\r\n"):
      raw=sep.join([b"series,x,y",b'a,0,"1'+sep+b'2"',b"a,1,3",b"a,2,4",b""])
      with self.assertRaises(ValueError):analyze(raw)
      valid=sep.join([b"series,x,y",b"a,0,1",b"a,1,3",b"a,2,5",b""])
      self.assertEqual(analyze(valid)["series"][0]["native"]["least_squares"]["slope"],"2")
