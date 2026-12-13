import json,math,subprocess,sys,tempfile,unittest
from pathlib import Path
from terracore_ledger import analyze,COLUMNS

ROOT=Path(__file__).resolve().parent
HEADER=','.join(COLUMNS)+'\n'

class TerraCoreTest(unittest.TestCase):
    def test_usda_worked_example(self):
        s=analyze((ROOT/'usda-example.csv').read_text())['samples'][0]
        self.assertAlmostEqual(s['dry_soil_g'],485*27/34)
        self.assertAlmostEqual(s['bulk_density_g_cm3'],1.20,places=2)
        self.assertAlmostEqual(s['gravimetric_water_g_g'],.259,places=3)
        self.assertLess(abs(s['volumetric_water_cm3_cm3']-.3108),.001)

    def test_direct_example(self):
        s=analyze(HEADER+'core,A,100,150,120,,,2.65\n')['samples'][0]
        self.assertAlmostEqual(s['bulk_density_g_cm3'],1.2)
        self.assertAlmostEqual(s['gravimetric_water_g_g'],.25)
        self.assertAlmostEqual(s['volumetric_water_cm3_cm3'],.3)
        self.assertAlmostEqual(s['air_filled_porosity_fraction'],(1-1.2/2.65)-.3)

    def test_pooled_group_uses_mass_and_volume(self):
        d=analyze(HEADER+'1,A,100,150,120,,,\n2,A,200,240,220,,,\n3,B,100,150,120,,,\n')
        a=d['groups'][0]
        self.assertEqual(a['cores'],2)
        self.assertAlmostEqual(a['pooled_bulk_density_g_cm3'],340/300)
        self.assertAlmostEqual(a['pooled_gravimetric_water_g_g'],50/340)
        self.assertAlmostEqual(a['pooled_volumetric_water_cm3_cm3'],50/300)
        self.assertEqual(d['groups'][1]['group'],'B')

    def test_dry_above_wet_and_nonfinite_rejected(self):
        for invalid in ('core,A,100,150,160,,,\n','core,A,NaN,150,120,,,\n'):
            with self.assertRaises(ValueError):
                analyze(HEADER+invalid)

    def test_refuse_ambiguous_modes_and_invalid_subsample(self):
        for invalid in ('x,A,100,150,120,20,17,\n','x,A,100,150,,17,20,\n',
                        'x,A,100,150,,160,120,\n','x,A,100,150,,,20,\n'):
            with self.assertRaises(ValueError):
                analyze(HEADER+invalid)

    def test_duplicate_core_and_bad_columns_rejected(self):
        row='x,A,100,150,120,,,\n'
        for raw in (HEADER+row+row, HEADER+row.rstrip()+',extra', 'core,group\nx,A\n'):
            with self.assertRaises(ValueError):
                analyze(raw)

    def test_pore_check_does_not_emit_impossible_air(self):
        d=analyze(HEADER+'x,A,100,170,120,,,2.0\n')
        self.assertIsNone(d['samples'][0]['air_filled_porosity_fraction'])
        self.assertEqual(d['samples'][0]['flags'],['water_exceeds_inferred_pore_space'])
        self.assertEqual(d['groups'][0]['flagged_cores'],1)

    def test_zero_water_not_missing(self):
        x=analyze(HEADER+'x,A,100,140,140,,,\n')['samples'][0]
        self.assertEqual(x['gravimetric_water_g_g'],0)
        self.assertIsNone(x['porosity_fraction'])

    def test_water_density_is_configurable(self):
        x=analyze(HEADER+'x,A,100,140,120,,,\n',1.05)['samples'][0]
        self.assertAlmostEqual(x['water_cm3'],20/1.05)

    def test_cli_usda_and_flags(self):
        api=[sys.executable,ROOT/'terracore_ledger.py']
        p=subprocess.run(api+[ROOT/'usda-example.csv'],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(json.loads(p.stdout)['samples'][0]['core'],'USDA-example')
        p=subprocess.run(api+[ROOT/'sample-batch.csv'],capture_output=True,text=True)
        self.assertEqual(p.returncode,1,p.stderr)
        self.assertEqual(len(json.loads(p.stdout)['samples']),3)
