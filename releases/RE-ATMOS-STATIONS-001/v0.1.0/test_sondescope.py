import json, math, subprocess, sys, unittest
from pathlib import Path
from sondescope import parse, query, dist
data=Path('igra-midwest.txt').read_bytes()
def q(**changes):
    args=dict(lat=39.8,lon=-89.65,start=2000,end=2020,radius=450,limit=5)
    return query(data,**(args|changes))
class ScopeTest(unittest.TestCase):
    def test_real_candidates(self):
        self.assertEqual([s['id'] for s in q()['stations']],['USM00074560','USM00074455','USM00072440'])
        self.assertEqual(q()['stations'],json.loads(Path('GLOBAL-CHECK.json').read_text())['stations'])
    def test_distance_independent(self):
        xyz=lambda p,l:(math.cos(p)*math.cos(l),math.cos(p)*math.sin(l),math.sin(p))
        a=xyz(*map(math.radians,(39.8,-89.65)));b=xyz(*map(math.radians,(40.1517,-89.3383)))
        chord=math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))
        self.assertAlmostEqual(q()['stations'][0]['distance_km'],12742.0176*math.asin(chord/2),places=6)
    def test_input_anomalies(self):
        self.assertEqual((q()['mobile_excluded'],q()['unidentified_summary_rows']),(1,1))
        self.assertIn('NIŠ',[v['name'] for v in parse(data) if v])
    def test_bad_and_duplicate(self):
        with self.assertRaises(ValueError): list(parse(b'BAD'))
        with self.assertRaises(ValueError): list(parse(data+data))
    def test_filtration(self):
        self.assertEqual(q(radius=30)['stations'],[])
        self.assertEqual(q(limit=1)['within_radius'],3)
        self.assertEqual(len(q(limit=1)['stations']),1)
        self.assertEqual(q(start=2027,end=2030)['stations'],[])
    def test_seam_and_bounds(self):
        self.assertAlmostEqual(dist(0,179,0,-179),222.39016,places=4)
        with self.assertRaises(ValueError): q(lat=91)
        with self.assertRaises(ValueError): q(start=2020,end=2010)
    def test_cli(self):
        output=subprocess.check_output([sys.executable,'-B','sondescope.py','igra-midwest.txt','39.8','-89.65','2000','2020','--radius','450','--limit','5'],text=True)
        self.assertEqual(json.loads(output),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
