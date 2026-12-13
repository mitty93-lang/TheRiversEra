import json,math,subprocess,sys,unittest
from pathlib import Path
from contourloft import Curve,parse

ROOT=Path(__file__).resolve().parent

class ContourLoftTest(unittest.TestCase):
    def test_cone_closed_form_for_partial_queries(self):
        # A=pi*z^2 is a unit-slope cone.
        c=Curve([0,3],[0,9*math.pi],"conic")
        for z in (.1,1.5,2.9,3.0):
            self.assertAlmostEqual(c.at_stage(z)['volume_above_first_stage'],math.pi*z**3/3)
            self.assertAlmostEqual(c.at_stage(z)['area'],math.pi*z*z)

    def test_prism_exact_in_both_methods(self):
        for name in ('conic','end-area'):
            self.assertAlmostEqual(Curve([10,20],[4,4],name).at_stage(15)['volume_above_first_stage'],20)

    def test_end_area_plane_analytic(self):
        model=Curve([0,10],[4,14],'end-area')
        self.assertAlmostEqual(model.at_stage(7)['volume_above_first_stage'],4*7+49/2)

    def test_inverse_forward_round_trip(self):
        for name in ('conic','end-area'):
            c=Curve([0,3,7],[0,20,150],name)
            for z in (.05,.3,1.5,3,3.2,6.7,7):
                recovered=c.at_volume(c.at_stage(z)['volume_above_first_stage'])['stage_low']
                self.assertAlmostEqual(recovered,z,places=12)

    def test_inversion_reports_flat_range(self):
        c=Curve([0,3,10],[0,0,4],'conic')
        self.assertEqual(c.at_volume(0),{'relative_volume':0,'stage_low':0,'stage_high':3})

    def test_rejects_nonascending_stage_or_area(self):
        for raw in ('stage,area\n0,2\n0,3\n','stage,area\n0,2\n1,1\n',
                    'stage,area\n0,2\n1,NaN\n','stage,area\n0,2\n1,-1\n','a,b\n1,2\n2,3\n'):
            with self.assertRaises(ValueError):
                parse(raw)

    def test_stage_or_volume_out_of_bounds(self):
        c=Curve([0,1],[1,2],'conic')
        for v in (-.01,10,float("nan")):
            with self.assertRaises(ValueError):
                c.at_stage(v)
            with self.assertRaises(ValueError):
                c.at_volume(v)

    def test_real_usgs_sparse_reconstruction(self):
        p=subprocess.run([sys.executable,ROOT/'contourloft.py',ROOT/'memphis-usgs.csv','--units','us',
                          '--stage','717','--volume','150'],capture_output=True,text=True,check=True)
        d=json.loads(p.stdout)
        self.assertEqual(d['units']['volume'],'acre-ft')
        conic=d['methods']['conic']['nodes'][-1]
        trap=d['methods']['end-area']['nodes'][-1]
        self.assertAlmostEqual(conic['reference_relative_volume'],202.72)
        self.assertAlmostEqual(conic['volume_above_first_stage'],200.4922216625795)
        self.assertAlmostEqual(trap['volume_above_first_stage'],203.045)
        self.assertGreater(d['methods']['conic']['volume_queries'][0]['stage_low'],716)

    def test_subslice_agrees_with_numeric_integration(self):
        c=Curve([2,9],[4,36],'conic')
        t=.7
        step=7*t/100000
        summed=math.fsum((2+4*(i+.5)*step/7)**2*step for i in range(100000))
        self.assertAlmostEqual(c.part(0,t)[0],summed,places=8)

    def test_precision_loss_cannot_create_apparent_flat(self):
        with self.assertRaisesRegex(ValueError,'precision'):
            Curve([-1e14,1e14,1e14+.015625],[1e14,1e14,1e14],'conic')
