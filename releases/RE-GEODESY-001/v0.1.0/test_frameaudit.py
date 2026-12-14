import itertools,math,subprocess,sys,tempfile,unittest
from pathlib import Path
from frameaudit import A,B,E2,C,G,fwd,inverse,run

class Tests(unittest.TestCase):
    def test_published_epsg_xyz(self):
        p=run("epsg-control.csv","audit",.02)["points"][0]
        self.assertEqual(p["status"],"match")
        self.assertLess(p["residual_norm_m"],.0006)
    def test_published_epsg_geographic(self):
        lat,lon,h=inverse(3771793.968,140253.342,5124304.349)
        self.assertLess(abs(lat-(53+48/60+33.82/3600)),1e-8)
        self.assertLess(abs(lon-(2+7/60+46.38/3600)),1e-8)
        self.assertLess(abs(h-73),.001)
    def test_independent_bowring_and_roundtrips(self):
        for lat,lon,h in itertools.product((-89.99,-77,-35,-1,0,3,45,78,89.999),(-179,-97,-5,0,77,123,180),(-900,0,73,9100)):
            x,y,z=fwd(lat,lon,h);distance=math.hypot(x,y)
            q=math.atan2(z*A,distance*B)
            theta=math.atan2(z+((A*A-B*B)/(B*B))*B*math.sin(q)**3,
                            distance-E2*A*math.cos(q)**3)
            solved=inverse(x,y,z)
            self.assertLess(abs(solved[0]-math.degrees(theta)),1e-9)
            self.assertLess(math.dist(fwd(*solved),[x,y,z]),2e-7)
    def test_poles_equator_and_centre(self):
        self.assertEqual(inverse(0,0,B+12),[90,None,12])
        self.assertEqual(inverse(0,0,-B-12),[-90,None,12])
        self.assertEqual(fwd(0,0,0),[A,0,0])
        with self.assertRaises(ValueError): inverse(0,0,0)
    def test_swapped_and_scaled_patterns(self):
        t=self.case("audit",G+C,["x,2.12955,53.809394444444444,73,3771793.968,140253.342,5124304.349","y,53.809394444444444,2.12955,73,3771.793968,140.253342,5124.304349"])
        self.assertEqual([p["verified_alternative_patterns"] for p in t["points"]],[["geographic-angle-columns-swapped"],["cartesian-values-in-kilometers"]])
        self.assertEqual(t["review_count"],2)
    def test_invalid_row_audited_without_silencing_good_coordinate(self):
        t=self.case("forward",G,["bad,98,0,0","equator,0,0,0"])
        self.assertEqual([x["status"] for x in t["points"]],["invalid-point","converted"])
    def test_duplicate_identifier_rejected(self):
        with self.assertRaisesRegex(ValueError,"duplicate"): self.case("inverse",C,["a,6378137,0,0","a,6378137,0,0"])
    def test_cli_exact(self):
        self.assertEqual(subprocess.check_output([sys.executable,"frameaudit.py","audit","epsg-control.csv","--strict"]),Path("EXAMPLE-RESULT.json").read_bytes())
    def case(self,mode,k,rows):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t,"points.csv");p.write_text("id,"+",".join(k)+"\n"+"\n".join(rows)+"\n")
            return run(p,mode,.02)
if __name__=="__main__": unittest.main()
