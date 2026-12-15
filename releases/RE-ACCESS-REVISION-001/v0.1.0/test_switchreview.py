import json,unittest
from itertools import product
from pathlib import Path
from switchreview import solve,run,train
class Tests(unittest.TestCase):
 def test_fixture(self):
    x=json.loads(Path(__file__).with_name('EXAMPLE.json').read_text())
    y=solve(x); c,b=y['calibrated'],y['fixed_threshold_reference']
    self.assertEqual((c['threshold'],c['document'],c['final_revision']),(65,'x = 2',3))
    self.assertEqual(tuple(c['metrics'][k] for k in ('previews','commits','stale_rejections','undos')),(2,1,2,1))
    self.assertEqual(b['metrics']['previews'],3)
 def test_exhaustive_revision_guard(self):
    alphabet=(['pulse',90],['confirm',0],['confirm',1],['external','b'],['cancel'])
    for ev in product(alphabet,repeat=4):
      r=run(dict(document='a',options=[[0,1,'x']],calibration=[[5,False],[90,True]],events=list(ev)))
      # Separate oracle uses a token invalidated by external write, not a saved revision.
      rev=0;doc='a';fresh=False;commits=0
      for k,*args in ev:
        if k=='pulse':fresh=True
        elif k=='external':rev+=1;doc='b';fresh=False
        elif k=='cancel':fresh=False
        elif fresh and args[0]==rev:rev+=1;doc='x';commits+=1;fresh=False
      self.assertEqual((r['final_revision'],r['document'],r['metrics']['commits']),(rev,doc,commits))
 def test_does_not_commit_and_invalid(self):
    x=dict(document='a',options=[[0,1,'x']],calibration=[[5,False],[90,True]],events=[['pulse',90],['edit_preview','never executed']])
    self.assertEqual(run(x)['document'],'a')
    with self.assertRaises(ValueError):
      solve(json.loads(Path(__file__).with_name('INVALID.json').read_text()))
