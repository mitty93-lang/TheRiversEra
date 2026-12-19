import itertools,unittest
from diagnostic_phase_pair_early_stop import finish
class Stop(unittest.TestCase):
 def test_literal_compatible_truth(self):
  for f,e in itertools.product(range(3),repeat=2):
   n=2*f+e+1
   for truth in (0,1):
    for reports in itertools.product((0,1,None),repeat=n):
     if reports.count(None)>e or sum(x is not None and x!=truth for x in reports)>f:continue
     expected=None
     for i in range(1,n+1):
      viable={s for s in (0,1) if sum(x is not None and x!=s for x in reports[:i])<=f}
      if len(viable)==1:
       expected=(i,viable.pop());break
     self.assertEqual(finish(reports,f,e),expected)
     self.assertIsNotNone(expected)
 def test_tight_best_worst(self):
  for f,e in itertools.product(range(4),repeat=2):
   self.assertEqual(finish([1]*(f+1),f,e),(f+1,1))
   report=[None]*e+[0]*f+[1]*(f+1)
   self.assertEqual(finish(report,f,e),(2*f+e+1,1))
