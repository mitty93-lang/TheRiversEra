import csv,io,json,math,subprocess,sys,unittest
from pathlib import Path
from lumenlattice import analyze,compile_fixture,lux_at

ROOT=Path(__file__).resolve().parent
def source(x=0,y=0,h=2,n=1,flux=600):
    return compile_fixture({'x_m':x,'y_m':y,'height_m':h,'lumens':flux,'beam_power':n})

def example():
    return json.loads((ROOT/'layout-example.json').read_text())

class LumenLatticeTest(unittest.TestCase):
    def test_inverse_square_on_axis(self):
        a,b=lux_at(0,0,[source(h=2)]),lux_at(0,0,[source(h=4)])
        self.assertAlmostEqual(a,600/(math.pi*4))
        self.assertAlmostEqual(a/b,4)

    def test_horizontal_cosines_off_axis(self):
        h=2;r=2
        # n=1 gives Lambertian cos(theta) emission and horizontal cosine incidence.
        expected=600/math.pi*h*h/(h*h+r*r)**2
        self.assertAlmostEqual(lux_at(r,0,[source(h=h)]),expected)

    def test_source_integration_matches_exact_disk_flux(self):
        # Direct quadrature of E(r) over concentric rings, compared to the analytic
        # angular integral on a cone enclosing the same disk.
        r_max,h,n,flux=5,2,2,600
        step=r_max/20_000
        f=source(h=h,n=n,flux=flux)
        numeric=math.fsum(2*math.pi*r*step*lux_at(r,0,[f])
                          for i in range(20_000) if (r:=(i+.5)*step)>0)
        exact=flux*(1-(h/math.sqrt(r_max*r_max+h*h))**(n+1))
        self.assertLess(abs(numeric-exact),1e-5)

    def test_equal_flux_layout_tradeoff_and_refinement(self):
        d,_=analyze(example(),True)
        a,b=d['layouts']
        self.assertEqual(a['declared_downward_flux_lm'],b['declared_downward_flux_lm'])
        self.assertGreater(b['minimum_to_average'],a['minimum_to_average'])
        self.assertLess(abs(b['refinement']['average_change_lux']),1)
        self.assertEqual(b['refinement']['samples'],2400)

    def test_zero_source_defined_summary(self):
        d=example()
        d['layouts']=[dict(id='dark',fixtures=[dict(x_m=0,y_m=0,height_m=2,lumens=0,beam_power=1)])]
        result,_=analyze(d)
        self.assertIsNone(result['layouts'][0]['minimum_to_average'])
        self.assertEqual(result['layouts'][0]['average_lux'],0)

    def test_boundary_and_nonfinite_inputs(self):
        for x in (0,float('nan'),True):
            d=example()
            d['layouts'][0]['fixtures'][0]['height_m']=x
            with self.assertRaises(ValueError):
                analyze(d)

    def test_work_budget_rejects_large_combinations(self):
        d=example()
        d['plane'].update(nx=300,ny=300)
        d['layouts'][0]['fixtures']*=10
        with self.assertRaisesRegex(ValueError,'work budget'):
            analyze(d,True)

    def test_fixture_superposition(self):
        f=source()
        self.assertEqual(lux_at(1,2,[f,f]),2*lux_at(1,2,[f]))

    def test_coarse_grid_warns_about_underresolved_spike(self):
        doc={'plane':{'width_m':4,'length_m':4,'nx':2,'ny':2},'target_lux':100,
             'layouts':[{'id':'focused','fixtures':[{'x_m':1,'y_m':1,'height_m':.1,'lumens':100,'beam_power':200}]}]}
        result,_=analyze(doc)
        self.assertTrue(result['layouts'][0]['grid_overestimates_total_flux'])

    def test_cli_reference_grid_export(self):
        cmd=[sys.executable,ROOT/'lumenlattice.py',ROOT/'layout-example.json','--grid-csv','four-distributed']
        p=subprocess.run(cmd,text=True,capture_output=True,check=True)
        rows=list(csv.DictReader(io.StringIO(p.stdout)))
        self.assertEqual(len(rows),600)
        self.assertEqual(set(rows[0]),{'x_m','y_m','lux'})
