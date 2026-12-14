import csv,gzip,json,math,subprocess,sys,unittest
from pathlib import Path
from trackfolio import summarize,track,distance
p=Path('sandy.hurdat2');raw=p.read_bytes();id='AL182012';r=summarize(raw,id)
class TrackTests(unittest.TestCase):
    def test_real_case(self):
        self.assertEqual((r['fix_count'],r['peak_wind_kt'],r['minimum_pressure_hpa']),(45,100,940))
        self.assertEqual(len(r['marked_landfalls']),3)
        self.assertEqual(r['marked_landfalls'][-1],
          dict(datetime='2012-10-29T23:30Z',latitude=39.4,longitude=-74.4,event='L',status='EX',wind_kt=70,pressure_hpa=945))
    def test_separate_official_atcf(self):
        rows=list(csv.reader(gzip.decompress(Path('sandy-atcf.dat.gz').read_bytes()).decode('ascii').splitlines()))
        bytime={}
        for row in rows:
            z=[v.strip() for v in row];bytime[(z[2],z[3])]=(int(z[8]),int(z[9]),z[10])
        self.assertEqual(bytime['2012102923','30'],(70,945,'EX'))
        self.assertEqual(bytime['2012102505','25'],(100,954,'HU'))
        self.assertEqual(max(w for w,p,s in bytime.values()),100)
    def test_full_equals_excerpt(self):
        full=json.loads(Path('FULL-ARCHIVE-CHECK.json').read_text()); self.assertEqual(full['archive_storm_count'],1988)
        self.assertEqual({k:v for k,v in full.items() if not k.startswith('archive_')},
                         {k:v for k,v in r.items() if not k.startswith('archive_')})
    def test_historical_missing(self):
        v=summarize(Path('first1851.hurdat2').read_bytes(),'AL011851')
        self.assertEqual((v['fix_count'],v['missing_pressure_fixes'],v['minimum_pressure_hpa']),(14,14,None))
    def test_distance_benchmark(self):
        one=dict(latitude=0,longitude=179);two=dict(latitude=0,longitude=-179)
        self.assertAlmostEqual(distance(one,two),6371.0088*2*math.pi/180,places=7)
    def test_count_and_id_errors(self):
        with self.assertRaisesRegex(ValueError,'wrong fix count'):track(b'\n'.join(raw.splitlines()[:-1]),id)
        with self.assertRaisesRegex(ValueError,'not in archive'):track(raw,'AL992012')
    def test_cli(self):
        output=subprocess.check_output([sys.executable,'-B','trackfolio.py',str(p),id],text=True)
        self.assertEqual(json.loads(output),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
