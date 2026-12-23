import json,subprocess,sys,unittest
from pathlib import Path
from planar_suite import OPERATIONS,solve
P=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def test_all_native_entries(self):
    book=json.loads((P/'workbook-example.json').read_text())
    args=[sys.executable,'-B',str(P/'planar_suite.py'),str(P/'workbook-example.json')]
    z=subprocess.run(args,capture_output=True);self.assertEqual(z.returncode,0,z.stderr);self.assertEqual(z.stdout,(P/'WORKBOOK-RESULT.json').read_bytes())
    out=json.loads(z.stdout);self.assertEqual(len(out['results']),18);self.assertEqual({r['operation'] for r in out['results']},set(OPERATIONS))
    for q,r in zip(book['queries'],out['results']):
        self.assertEqual(r['result'],OPERATIONS[q['operation']](q['input']))
    self.assertTrue(json.loads(subprocess.check_output(args+['--verify',str(P/'WORKBOOK-RESULT.json')]))['verified'])
 def test_reject_unknown_and_duplicate(self):
    with self.assertRaises(ValueError):solve({'queries':[{'id':'x','operation':'unknown','input':{}}]})
    q=json.loads((P/'workbook-example.json').read_text())['queries'][0]
    with self.assertRaises(ValueError):solve({'queries':[q,q]})
