import json,unittest,subprocess,sys,tempfile
from pathlib import Path
from urn_workbook import OPS,solve
P=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def test_workbook(self):
    args=[sys.executable,'-B',str(P/'urn_workbook.py'),str(P/'workbook-example.json')]
    z=subprocess.run(args,capture_output=True);self.assertEqual(z.returncode,0,z.stderr);self.assertEqual(z.stdout,(P/'WORKBOOK-RESULT.json').read_bytes())
    d=json.loads(z.stdout);self.assertEqual({r['operation'] for r in d['results']},set(OPS))
    for q,r in zip(json.loads((P/'workbook-example.json').read_bytes())['queries'],d['results']):self.assertEqual(r['result'],OPS[q['operation']](q['input']))
    self.assertTrue(json.loads(subprocess.check_output(args+['--verify',str(P/'WORKBOOK-RESULT.json')]))['verified'])
 def test_impossible_visible(self):
    with tempfile.TemporaryDirectory() as t:
        f=Path(t)/'held.json';f.write_text(json.dumps(dict(queries=[dict(id='impossible',operation='origin-posterior',input=json.loads((P/'impossible.json').read_bytes()))])))
        z=subprocess.run([sys.executable,'-B',str(P/'urn_workbook.py'),str(f)],capture_output=True)
        self.assertEqual(z.returncode,1);self.assertEqual(json.loads(z.stdout)['held_queries'],1);self.assertEqual(json.loads(z.stdout)['results'][0]['result']['status'],'hold')
 def test_invalid_queries(self):
    q=json.loads((P/'workbook-example.json').read_bytes())['queries'][0]
    for bad in ([],[q,q],[dict(q,operation='unknown')]):
        with self.assertRaises(ValueError):solve({'queries':bad})
