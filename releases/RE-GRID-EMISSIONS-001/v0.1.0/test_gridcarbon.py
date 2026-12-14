import csv,json,subprocess,sys,unittest
from decimal import Decimal as D
from pathlib import Path
from gridcarbon import ledger
p=Path('egrid2023-subregions.csv');raw=p.read_bytes();v=ledger(raw,2023)
ref=json.loads(Path('SOURCE-BENCHMARK.json').read_text())
class GridTests(unittest.TestCase):
    def test_epa_pdf_all_and_national(self):
        self.assertEqual(len(v['subregions']),27)
        for r in v['subregions']:
            self.assertTrue(r['matches_within_point_one_lb_per_mwh'])
            self.assertEqual(D(r['recalculated_lb_per_mwh']).quantize(D('.1')),D(ref['pdf_subregion_lb_per_mwh'][r['subregion']]))
        self.assertEqual(D(v['generation_mwh']),D(ref['national']['USNGENAN']))
        self.assertEqual(D(v['co2_short_tons']),D(ref['national']['USCO2AN']))
        self.assertEqual(D(v['generation_weighted_lb_per_mwh']).quantize(D('.1')),D(ref['national']['pdf_lb_per_mwh']))
    def test_independent_weighting(self):
        rows=list(csv.reader(p.read_text().splitlines()))[1:]
        gen=sum(D(x[2]) for x in rows);mass=sum(D(x[3]) for x in rows)
        expected=mass*2000/gen
        self.assertEqual(D(v['generation_weighted_lb_per_mwh']),expected.quantize(D('.000001')))
        self.assertEqual(D(v['generation_weighted_kg_per_mwh']),(expected*D('.45359237')).quantize(D('.000001')))
        self.assertNotEqual(v['generation_weighted_lb_per_mwh'],v['unweighted_mean_lb_per_mwh'])
    def test_single_region(self):
        r=ledger(raw,2023,['RFCE'])
        self.assertEqual(r['selected_subregions'],1)
        self.assertEqual(r['generation_weighted_lb_per_mwh'],r['subregions'][0]['recalculated_lb_per_mwh'])
    def test_wrong_published_rate(self):
        x=raw.splitlines(keepends=True)
        part=x[1].strip().split(b',')
        x[1]=b','.join([*part[:-1],b'0'])+b'\n'
        self.assertFalse(ledger(b''.join(x),2023)['subregions'][0]['matches_within_point_one_lb_per_mwh'])
    def test_zero_duplicate_and_year(self):
        with self.assertRaises(ValueError):ledger(raw,2024)
        with self.assertRaises(ValueError):ledger(raw,2023,['RFCE','RFCE'])
        with self.assertRaisesRegex(ValueError,'duplicate'):ledger(raw+raw.splitlines(keepends=True)[1],2023)
        with self.assertRaisesRegex(ValueError,'positive'):ledger(raw.replace(b'5096872.779',b'0'),2023)
    def test_cli(self):
        out=subprocess.check_output([sys.executable,'-B','gridcarbon.py',str(p),'2023'])
        self.assertEqual(json.loads(out),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
