import json,subprocess,sys,unittest
from pathlib import Path
from phasecalendar import calendar,events
p=Path('usno2024.json'); raw=p.read_bytes()
class Checks(unittest.TestCase):
 def test_official_rendered_september(self):
    x=calendar(raw)
    for stamp in (b'20240903T015500Z',b'20240911T060500Z',b'20240918T023400Z',b'20240924T185000Z'):self.assertIn(b'DTSTART:'+stamp+b'\r\n',x)
 def test_count_and_ids(self):
    out=calendar(raw).split(b'\r\n')
    ids=[x for x in out if x.startswith(b'UID:')]
    self.assertEqual(len(ids),50);self.assertEqual(len(set(ids)),50);self.assertEqual(len(events(raw)),50)
 def test_bounds(self):
    with self.assertRaises(ValueError):calendar(raw.replace(b'03:30',b'25:30',1))
 def test_out_of_order(self):
    j=json.loads(raw);j['phasedata'][0],j['phasedata'][1]=j['phasedata'][1],j['phasedata'][0]
    with self.assertRaises(ValueError):calendar(json.dumps(j))
 def test_missing(self):
    j=json.loads(raw);j['phasedata'].pop(10)
    with self.assertRaises(ValueError):calendar(json.dumps(j))
 def test_cli(self):
    self.assertEqual(subprocess.check_output([sys.executable,'-B','phasecalendar.py',str(p)]),Path('EXAMPLE-RESULT.ics').read_bytes())
