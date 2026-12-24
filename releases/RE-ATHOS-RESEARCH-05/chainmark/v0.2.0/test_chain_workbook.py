from fractions import Fraction as F
from itertools import product
import json,subprocess,sys,unittest
from pathlib import Path
from chain_workbook import workbook
D=Path(__file__).parent
class Tests(unittest.TestCase):
 def test_independent_paths(self):
    for a,b in product(range(4),repeat=2):
      rows=[[F(a,3),1-F(a,3)],[F(b,3),1-F(b,3)]]
      for start in [[F(1),F(0)],[F(1,2),F(1,2)]]:
       for steps in range(5):
        for target in range(2):
         d={"chain":{"states":["a","b"],"start":list(map(str,start)),"transition":[list(map(str,r)) for r in rows],"steps":steps},"targets":[["a","b"][target]]}
         actual=workbook(d);visits=[F(0),F(0)];trans=[[F(0),F(0)],[F(0),F(0)]];hit=[F(0)]*(steps+1);unarr=[[F(0),F(0)] for _ in range(steps+1)]
         for seq in product(range(2),repeat=steps+1):
          p=start[seq[0]]
          for i,j in zip(seq,seq[1:]):p*=rows[i][j]
          for i in seq:visits[i]+=p
          for i,j in zip(seq,seq[1:]):trans[i][j]+=p
          if target in seq:hit[seq.index(target)]+=p
          for t in range(steps+1):
           if target not in seq[:t+1]:unarr[t][seq[t]]+=p
         self.assertEqual(actual["expected_sampled_visits_including_start"],list(map(str,visits)))
         self.assertEqual(actual["expected_transition_counts"],[list(map(str,r)) for r in trans])
         self.assertEqual(actual["first_arrival_by_step"],list(map(str,hit)))
         self.assertEqual(actual["unarrived_state_mass_by_step"],[list(map(str,r)) for r in unarr])
         self.assertEqual(actual["survival_by_step"],[str(sum(r)) for r in unarr])
         self.assertEqual(actual["conditional_mean_arrival_step"],str(sum(i*v for i,v in enumerate(hit))/sum(hit)) if sum(hit) else None)
 def test_all_targets(self):
    d=json.loads((D/"workbook-example.json").read_text());d["targets"]=d["chain"]["states"]
    r=workbook(d);self.assertEqual(r["first_arrival_by_step"][0],"1");self.assertEqual(r["conditional_mean_arrival_step"],"0")
 def test_validation(self):
    d=json.loads((D/"workbook-example.json").read_text())
    for value in ([],["bad"],["a","a"]):
     with self.assertRaises(ValueError):workbook(dict(d,targets=value))
 def test_cli(self):
    self.assertEqual(subprocess.check_output([sys.executable,str(D/"chain_workbook.py"),str(D/"workbook-example.json")]),(D/"WORKBOOK-EXPECTED.json").read_bytes())
