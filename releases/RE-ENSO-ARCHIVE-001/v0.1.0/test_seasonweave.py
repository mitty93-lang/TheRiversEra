import json,subprocess,sys,unittest
from pathlib import Path
from seasonweave import runs
p=Path('oni-1996-1999.txt');raw=p.read_bytes()
class Test(unittest.TestCase):
 def test_archived_event(self):
    x=runs(raw);self.assertEqual(x['season_count'],48)
    a,b=x['episodes'];self.assertEqual((a['start'],a['end'],a['seasons'],a['peak_c']),('1997 AMJ','1998 MAM',12,'2.37'))
    self.assertTrue(b['touches_end'])
 def test_independent_crosscheck(self):
    a=runs(raw)['episodes'][0]
    self.assertEqual(f"{a['start']} {a['end']} {a['seasons']}",Path('INDEPENDENT-WARM.txt').read_text().strip())
 def test_missing(self):
    ls=raw.splitlines(keepends=True)
    with self.assertRaises(ValueError):runs(b''.join(ls[:12]+ls[13:]))
 def test_duplicate(self):
    with self.assertRaises(ValueError):runs(raw+raw.splitlines(keepends=True)[-1])
 def test_boundary_4_vs_5(self):
    ls=raw.splitlines(keepends=True);a=next(i for i,r in enumerate(ls) if b'AMJ 1997' in r)
    self.assertFalse(runs(b''.join(ls[:1]+ls[a:a+4]))['episodes'])
    self.assertEqual(runs(b''.join(ls[:1]+ls[a:a+5]))['episodes'][0]['seasons'],5)
 def test_cli(self):
    actual=subprocess.check_output([sys.executable,'-I','-B','seasonweave.py',str(p)])
    self.assertEqual(json.loads(actual),json.loads(Path('EXAMPLE-RESULT.json').read_bytes()))
