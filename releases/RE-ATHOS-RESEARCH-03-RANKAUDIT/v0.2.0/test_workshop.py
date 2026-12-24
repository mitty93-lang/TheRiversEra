import json,subprocess,sys,tempfile,unittest,itertools
from pathlib import Path
from fractions import Fraction as F
from workshop import agreement,analyze
class Workshop(unittest.TestCase):
 def test_complete(self):
    root=Path(__file__).parent
    with tempfile.TemporaryDirectory() as t:
      p=Path(t)/"result"
      def run(cmd):return subprocess.run([sys.executable,str(root/"workshop.py"),cmd,str(root/"lesson.json"),str(p)],capture_output=True)
      a=run("study");self.assertEqual(a.returncode,0);self.assertEqual(json.loads(a.stdout)["undefined"],1)
      c=json.loads((p/"study.json").read_text())["cases"]
      self.assertEqual(c[0]["spearman"]["native"]["rho_squared_exact"],"25/1444")
      self.assertEqual(c[1]["kendall"]["tau_b_decimal"],"-1")
      self.assertEqual(c[2]["kendall"]["status"],"undefined_constant_ranking")
      self.assertIn(b"<svg",(p/"report.html").read_bytes())
      self.assertEqual(run("verify").returncode,0);self.assertEqual(run("study").returncode,2)
      (p/"pairs.csv").write_text("changed");self.assertEqual(run("verify").returncode,2)
 def test_exhaustive_ties(self):
    for x in itertools.product(range(3),repeat=4):
      for y in itertools.product(range(3),repeat=4):
        r=agreement([[str(a),str(b)] for a,b in zip(x,y)])
        c=d=0;fx=fy=both=0
        for i in range(4):
          for j in range(i+1,4):
            a=x[i]-x[j];b=y[i]-y[j]
            c+=a*b>0;d+=a*b<0;fx+=a==0 and b!=0;fy+=b==0 and a!=0;both+=a==b==0
        self.assertEqual(r["pair_counts"],dict(concordant=c,discordant=d,first_only_tie=fx,second_only_tie=fy,both_tied=both))
        den=(c+d+fx)*(c+d+fy)
        self.assertEqual(r["kendall"]["denominator_squared"],den)
        self.assertEqual(r["kendall"]["tau_squared_exact"],str(F((c-d)**2,den)) if den else None)
        def rank(xs):return [F(1)+sum(z<v for z in xs)+F(sum(z==v for z in xs)-1,2) for v in xs]
        a,b=rank(x),rank(y);m=F(5,2);dot=sum((i-m)*(j-m) for i,j in zip(a,b));div=sum((i-m)**2 for i in a)*sum((j-m)**2 for j in b)
        self.assertEqual(r["spearman"]["native"]["rho_squared_exact"] if div else None,str(F(dot**2,div)) if div else None)
 def test_boundary(self):
    r=agreement([["1","1"],["1","1"],["2","2"]]);self.assertEqual(r["pair_counts"]["both_tied"],1)
    self.assertEqual(r["kendall"]["tau_b_decimal"],"1");self.assertEqual(r["spearman"]["native"]["spearman_rho"],"1")
 def test_bad(self):
    for pairs in ([["1","1"]],[["1","2"],["NaN","3"]],[[1,"1"],["2","2"]]):
      with self.assertRaises(ValueError):agreement(pairs)
    with self.assertRaises(ValueError):analyze({"cases":[{"id":"Invalid","pairs":[["1","2"],["2","3"]]}]})
