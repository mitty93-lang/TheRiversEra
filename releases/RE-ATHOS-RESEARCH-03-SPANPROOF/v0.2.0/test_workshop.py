import unittest,tempfile,subprocess,sys,zipfile,io,itertools,json
from fractions import Fraction as F
from pathlib import Path
from workshop import *
ROOT=Path(__file__).resolve().parent
def testdata(left,right):return {"id":"case-enumeration","window":["-1","1"],"left":left,"right":right}
class Tests(unittest.TestCase):
 def test_fraction(self):
  r=study((ROOT/"example.json").read_bytes())["cases"]
  self.assertEqual(r[0]["categories"],{"left_only":"2","right_only":"1","both":"1","neither":"0"})
  self.assertEqual(r[0]["intersection_over_union"],"1/4")
  self.assertEqual(r[1]["categories"],{"left_only":"3/4","right_only":"1/2","both":"1/4","neither":"1/2"})
  self.assertEqual(r[1]["left_native"]["clipped_spans"],1)
  self.assertEqual(r[1]["right_native"]["outside_spans"],1)
  self.assertIsNone(r[2]["intersection_over_union"])
 def test_reference(self):
  endpoints=[F(i,2) for i in range(-3,4)]
  spans=[[]]+[[[str(x),str(y)]] for x,y in itertools.combinations(endpoints,2)]
  spans += [[["-1","1/2"],["-1/2","1"]],[["-1","1"],["-1","1"]]]
  n=0
  for left,right in itertools.product(spans,repeat=2):
   r=analyze_case(testdata(left,right));expected={k:F(0) for k in ("left_only","right_only","both","neither")};h={}
   for i in range(-2,2):
    mid=F(2*i+1,4)
    ds=[sum(F(a)<=mid<F(b) for a,b in s) for s in (left,right)]
    l,k=ds;cat="both" if l and k else "left_only" if l else "right_only" if k else "neither"
    expected[cat]+=F(1,2);key=f"{l},{k}";h[key]=h.get(key,F(0))+F(1,2)
   self.assertEqual(r["categories"],{k:str(v) for k,v in expected.items()})
   self.assertEqual(r["depth_pair_lengths"],{k:str(v) for k,v in h.items()})
   n+=1
  self.assertEqual(n,576)
 def test_invalid(self):
  for c in [testdata([["1","0"]],[]),testdata([["0","1/999983"]],[["0","1/999979"]]),testdata([[True,"1"]],[]),dict(testdata([],[]),id="=x"),testdata([["-1000000000","1/1000000"]],[])]:
   with self.assertRaises(ValueError):analyze_case(c)
  with self.assertRaises(ValueError):study(b'{"cases":[],"cases":[]}')
 def test_utf8_contract(self):
  raw=(ROOT/"example.json").read_bytes();self.assertEqual(study(raw)["schema"],SCHEMA)
  for encoding in ("utf-16","utf-16-le","utf-32","utf-32-le"):
   with self.assertRaises(ValueError):study(raw.decode("utf-8").encode(encoding))
 def test_cli(self):
  raw=(ROOT/"example.json").read_bytes()
  with tempfile.TemporaryDirectory() as t:
   out=Path(t)/"review.zip"
   cli=lambda m:subprocess.run([sys.executable,"-B",str(ROOT/"workshop.py"),m,str(ROOT/"example.json"),str(out)],capture_output=True)
   self.assertEqual(cli("export").returncode,0);self.assertEqual(cli("verify").returncode,0);self.assertEqual(cli("export").returncode,2)
   self.assertEqual(out.read_bytes(),export(raw))
   with zipfile.ZipFile(out) as z:
    self.assertEqual(z.read("input.json"),raw)
    for row in z.read("SHA256SUMS").decode().splitlines():
     h,n=row.split("  ");self.assertEqual(h,sha(z.read(n)))
   out.write_bytes(out.read_bytes()+b"x");self.assertEqual(cli("verify").returncode,2)
if __name__=="__main__":unittest.main()
