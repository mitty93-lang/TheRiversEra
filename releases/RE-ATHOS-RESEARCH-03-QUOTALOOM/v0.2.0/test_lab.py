import json,subprocess,sys,tempfile,unittest,itertools
from pathlib import Path
from fractions import Fraction as F
from lab import analyze,total
class Lab(unittest.TestCase):
 def test_full_journey(self):
    root=Path(__file__).parent
    with tempfile.TemporaryDirectory() as t:
      p=Path(t)/"study"
      def run(k):return subprocess.run([sys.executable,str(root/"lab.py"),k,str(root/"lesson.json"),str(p)],capture_output=True)
      a=run("study");self.assertEqual(a.returncode,0);self.assertEqual(json.loads(a.stdout)["decrease_transitions"],1)
      d=json.loads((p/"study.json").read_text())["scenarios"]
      self.assertEqual([r["units"] for r in d[0]["totals"][0]["native"]["rows"]],[14,9,6])
      self.assertEqual(d[1]["transitions"][0]["delta"],{"alpha":1,"beta":1,"gamma":-1})
      self.assertEqual(d[2]["totals"][2]["optimal_tie_choices"],3)
      self.assertIn(b'class="loss"',(p/"report.html").read_bytes())
      self.assertEqual(run("verify").returncode,0);self.assertEqual(run("study").returncode,2)
      (p/"allocations.csv").write_text("modified");self.assertEqual(run("verify").returncode,2)
 def test_independent_compositions(self):
    for w in itertools.product(range(4),repeat=3):
      if not sum(w):continue
      for n in range(9):
        r=total(n,dict(zip("abc",w)));q=[F(n*x,sum(w)) for x in w]
        e=[sum(abs(x-y) for x,y in zip((a,b,n-a-b),q)) for a in range(n+1) for b in range(n-a+1)]
        self.assertEqual(F(r["absolute_error"]),min(e))
        self.assertEqual(r["optimal_tie_choices"],e.count(min(e)))
 def test_ties_zero_and_conservation(self):
    r=total(0,{"a":0,"b":2})
    self.assertIsNone(r["cutoff"]);self.assertEqual(r["optimal_tie_choices"],1)
    r=total(2,{"c":1,"b":1,"a":1});self.assertEqual(r["cutoff_tied_ids"],["a","b","c"]);self.assertEqual(r["awards_among_tied"],2)
    self.assertEqual(r["optimal_tie_choices"],3)
    self.assertEqual(r["native"]["remainder_award_order"],["a","b"])
 def test_invalid(self):
    for w,start,stop in (({"a":0},0,2),({"a":True},0,2),({"a":1},True,2),({"a":1},0,101),({"a":1},2,1)):
      with self.assertRaises(ValueError):analyze({"scenarios":[{"id":"lesson","weights":w,"start":start,"stop":stop}]})
