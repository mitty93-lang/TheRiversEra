import unittest,json,subprocess,sys
from pathlib import Path
from habitat_workbook import solve,OPS
P=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def test_full_workbook(self):
    a=[sys.executable,'-B',str(P/'habitat_workbook.py'),str(P/'workbook-example.json')]
    z=subprocess.run(a,capture_output=True);self.assertEqual(z.returncode,0,z.stderr);self.assertEqual(z.stdout,(P/'WORKBOOK-RESULT.json').read_bytes())
    v=json.loads(z.stdout);self.assertEqual({r['operation'] for r in v['results']},set(OPS))
    self.assertEqual(v['results'][-1]['result']['minimum_total_units'],2)
    self.assertTrue(json.loads(subprocess.check_output(a+['--verify',str(P/'WORKBOOK-RESULT.json')]))['verified'])
 def test_invalid_queries(self):
    q={'id':'t','operation':'unknown','input':{}}
    with self.assertRaises(ValueError):solve({'queries':[q]})
    with self.assertRaises(ValueError):solve({'queries':[]})
