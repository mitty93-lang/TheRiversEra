import json,subprocess,sys,tempfile,unittest,itertools
from pathlib import Path
from fractions import Fraction as F
from workshop import study
class Workshop(unittest.TestCase):
 def test_full_journey(self):
    root=Path(__file__).parent
    with tempfile.TemporaryDirectory() as t:
      p=Path(t)/"result"
      def run(cmd):return subprocess.run([sys.executable,str(root/"workshop.py"),cmd,str(root/"lesson.json"),str(p)],capture_output=True)
      a=run("study");self.assertEqual(a.returncode,0);self.assertEqual(json.loads(a.stdout)["samples"],15)
      d=json.loads((p/"study.json").read_text())["cases"]
      self.assertEqual(d[0]["steps"][0]["original"],["741/100","861/100"])
      self.assertEqual(d[1]["steps"][0]["partition_union"],["-1/2","1/2"])
      self.assertEqual(d[1]["steps"][0]["sample_range"],["0","0"])
      self.assertEqual(d[2]["steps"][0]["partition_union"],["0","4"])
      self.assertEqual(run("verify").returncode,0);self.assertEqual(run("study").returncode,2)
      (p/"ranges.csv").write_text("modified");self.assertEqual(run("verify").returncode,2)
 def test_independent_box_grid(self):
    intervals=[(-3,-1),(-2,2),(0,0),(1,3)]
    for a,b in itertools.product(intervals,repeat=2):
      for op,fn in (("add",lambda x,y:x+y),("subtract",lambda x,y:x-y),("multiply",lambda x,y:x*y),("divide",lambda x,y:x/y)):
        if op=="divide" and b[0]<=0<=b[1]:continue
        spec={"inputs":{"a":list(map(str,a)),"b":list(map(str,b))},"steps":[{"name":"v","op":op,"left":"a","right":"b"},{"name":"diff","op":"subtract","left":"v","right":"v"}]}
        st=study(spec);rows=st["steps"]
        values=[fn(F(x),F(y)) for x,y in itertools.product(a,b)]
        self.assertEqual(tuple(map(F,rows[0]["original"])),(min(values),max(values)))
        for i,j in itertools.product(range(9),repeat=2):
          x=F(a[0])+F(i,8)*(a[1]-a[0]);y=F(b[0])+F(j,8)*(b[1]-b[0]);z=fn(x,y)
          lo,hi=map(F,rows[0]["partition_union"]);self.assertTrue(lo<=z<=hi)
        self.assertEqual(rows[1]["sample_range"],["0","0"])
 def test_midpoint_nonzero_decimal(self):
    r=study({"inputs":{"x":["0.000001","0.000002"]},"steps":[{"name":"v","op":"subtract","left":"x","right":"x"}]})
    self.assertEqual(r["steps"][0]["partition_union"],["-1/2000000","1/2000000"])
 def test_held(self):
    for st in ({"name":"v","op":"divide","left":"a","right":"a"},{"name":"v","op":"add","left":"bad","right":"a"}):
      with self.assertRaises(ValueError):study({"inputs":{"a":["-1","1"]},"steps":[st]})
