import unittest,subprocess,json,sys
from pathlib import Path
from combindex_workbook import solve,OPS
P=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def test_complete_workbook(self):
    args=[sys.executable,'-B',str(P/'combindex_workbook.py'),str(P/'workbook-example.json')]
    z=subprocess.run(args,capture_output=True);self.assertEqual(z.returncode,0,z.stderr);self.assertEqual(z.stdout,(P/'WORKBOOK-RESULT.json').read_bytes())
    d=json.loads(z.stdout);self.assertEqual({r['operation'] for r in d['results']},set(OPS))
    self.assertTrue(json.loads(subprocess.check_output(args+['--verify',str(P/'WORKBOOK-RESULT.json')]))['verified'])
    for q,r in zip(json.loads((P/'workbook-example.json').read_bytes())['queries'],d['results']):self.assertEqual(r['result'],OPS[q['operation']](q['input']))
 def test_invalid_query(self):
    d=json.loads((P/'workbook-example.json').read_bytes());q=d['queries'][0]
    with self.assertRaises(ValueError):solve({'queries':[q,q]})
    with self.assertRaises(ValueError):solve({'queries':[]})
    with self.assertRaises(ValueError):solve({'queries':[dict(q,operation='unknown')]})
