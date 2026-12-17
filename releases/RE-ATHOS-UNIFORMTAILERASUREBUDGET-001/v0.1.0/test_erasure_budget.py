import contextlib,io,json,runpy,unittest
from pathlib import Path
P=Path(__file__).resolve().parent
class Verify(unittest.TestCase):
 def test_exact_result_and_independent_oracles(self):
  f=io.StringIO()
  with contextlib.redirect_stdout(f):runpy.run_path(str(P/'uniformtail_erasure_budget.py'))
  self.assertEqual(json.loads(f.getvalue()),json.loads((P/'RESULT.json').read_bytes()))
  self.assertEqual(json.loads(f.getvalue())['independent_boundary_geometries'],15)
