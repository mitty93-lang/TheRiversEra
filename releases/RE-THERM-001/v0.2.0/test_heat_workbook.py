import unittest,subprocess,json,sys
from pathlib import Path
from heat_workbook import OPS,solve
P=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def test_workbook(self):
    a=[sys.executable,'-B',str(P/'heat_workbook.py'),str(P/'workbook-example.json')]
    z=subprocess.run(a,capture_output=True);self.assertEqual(z.returncode,0,z.stderr);self.assertEqual(z.stdout,(P/'WORKBOOK-RESULT.json').read_bytes())
    d=json.loads(z.stdout);self.assertEqual({r['operation'] for r in d['results']},set(OPS))
    for q,r in zip(json.loads((P/'workbook-example.json').read_bytes())['queries'],d['results']):self.assertEqual(r['result'],OPS[q['operation']](q['input']))
    self.assertTrue(json.loads(subprocess.check_output(a+['--verify',str(P/'WORKBOOK-RESULT.json')]))['verified'])
 def test_reject_invalid(self):
    q=json.loads((P/'workbook-example.json').read_bytes())['queries'][0]
    for bad in ([],[q,q],[dict(q,operation='unknown')]):
        with self.assertRaises(ValueError):solve({'queries':bad})
