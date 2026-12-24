import itertools,json
from pathlib import Path
import subprocess,sys,unittest
from spanproof import analyze,unique
ROOT=Path(__file__).resolve().parent
class Tests(unittest.TestCase):
    def test_fixture(self):
        r=analyze(json.loads((ROOT/'example.json').read_bytes()))
        self.assertEqual([r[k] for k in ('covered_units','gap_units','overlapping_units','peak_concurrency','clipped_spans','outside_spans')],[55,5,5,2,2,1])
    def test_discrete_oracle(self):
        edges=list(itertools.combinations(range(-1,6),2))
        for spans in itertools.combinations_with_replacement(edges,3):
            r=analyze(dict(window=[0,4],spans=list(map(list,spans))))
            bins=[sum(a<=i<b for a,b in spans) for i in range(4)]
            self.assertEqual(r['peak_concurrency'],max(bins))
            self.assertEqual(r['covered_units'],sum(bool(x) for x in bins))
            self.assertEqual(r['overlapping_units'],sum(x>1 for x in bins))
    def test_touching_not_overlapping(self):
        r=analyze(dict(window=[0,2],spans=[[0,1],[1,2]]))
        self.assertEqual(r['segments'],[[0,2,1]])
    def test_empty(self):
        r=analyze(dict(window=[-1,2],spans=[]))
        self.assertEqual(r['segments'],[[-1,2,0]])
    def test_10k(self):
        self.assertEqual(analyze(dict(window=[0,2],spans=[[1,2]]*10000))['peak_concurrency'],10000)
    def test_errors(self):
        for d in (dict(window=[True,2],spans=[]),dict(window=[0,0],spans=[]),dict(window=[0,2],spans=[[1,1]]),dict(window=[0,2],spans='x')):
            with self.assertRaises(ValueError):analyze(d)
        with self.assertRaises(ValueError):json.loads('{"a":1,"a":2}',object_pairs_hook=unique)
    def test_cli(self):
        cmd=[sys.executable,str(ROOT/'spanproof.py')]
        a=subprocess.run(cmd+[str(ROOT/'example.json')],check=True,capture_output=True)
        self.assertEqual(a.stdout,(ROOT/'EXPECTED.json').read_bytes())
        a=subprocess.run(cmd+[str(ROOT/'absent.json')],capture_output=True)
        self.assertEqual((a.returncode,a.stdout),(2,b''))
