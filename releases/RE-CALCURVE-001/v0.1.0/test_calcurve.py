import csv,json,subprocess,sys,tempfile,unittest
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
from calcurve import fit
P="pontius.csv"

def det(m):
    a,b,c=m
    return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])

class Tests(unittest.TestCase):
    def test_certified_coefficients_and_se(self):
        a=fit(P)
        for k,ref in [("coefficients",["0.673565789473684E-03","0.732059160401003E-06","-0.316081871345029E-14"]),("coefficient_standard_errors",["0.107938612033077E-03","0.157817399981659E-09","0.486652849992036E-16"])]:
            for v,x in zip(a[k],map(D,ref)):self.assertLess(abs(D(v)/x-1),D("8e-15"))
    def test_NIST_residual_reference(self):
        r=fit(P)
        self.assertEqual((r["observations"],r["residual_degrees_of_freedom"]),(40,37))
        for k,a in [("residual_standard_deviation","0.205177424076185E-03"),("r_squared","0.999999900178537"),("sum_squared_residuals","0.155761768796992E-05")]:
            self.assertLess(abs(D(r[k])/D(a)-1),D("8e-15"))
    def test_independent_Cramer_exact(self):
        with open(P) as f:
            xy=[tuple(map(F,(r["x"],r["y"]))) for r in csv.DictReader(f)]
        z=[[sum(x**(i+j) for x,y in xy) for j in range(3)] for i in range(3)]
        v=[sum(y*x**i for x,y in xy) for i in range(3)]
        normalized=[det([[v[i] if j==k else z[i][j] for j in range(3)] for i in range(3)])/det(z) for k in range(3)]
        self.assertEqual([F(x) for x in fit(P)["coefficient_exact_fractions"]],normalized)
    def test_authentic_csv_transcription_exact(self):
        text=Path("Pontius.dat").read_text()
        rows=[q.split() for q in text.split("Data:       y",1)[1].splitlines()[1:] if q.strip()]
        self.assertEqual(Path(P).read_text(),"x,y\n"+"".join(f"{x},{y}\n" for y,x in rows))
    def test_exact_curve_and_valid_range(self):
        p=self.fixture(["0,5","1,9","2,17","3,29","4,45","5,65"])
        r=fit(p,2,[F(2),F(9)])
        self.assertEqual(r["coefficient_exact_fractions"],["5","2","2"])
        self.assertEqual(r["predictions"][0]["estimated_y"],"17")
        self.assertEqual(r["predictions"][1]["status"],"outside-calibration-range")
    def test_rank_deficiency(self):
        with self.assertRaisesRegex(ValueError,"rank-deficient"):fit(self.fixture(["1,1","1,2","1,3","1,4"]))
    def test_cli_exact_output_and_gate(self):
        args=[sys.executable,"calcurve.py",P,"--predict","1650000","--predict","3100000"]
        self.assertEqual(subprocess.check_output(args),Path("EXAMPLE-RESULT.json").read_bytes())
        self.assertEqual(subprocess.run(args+["--require-interpolation"],capture_output=True).returncode,1)
    def test_invalid_and_degrees_of_freedom(self):
        with self.assertRaises(ValueError):fit(self.fixture(["0,NaN","1,1","2,2","3,3"]))
        with self.assertRaisesRegex(ValueError,"degrees of freedom"):fit(self.fixture(["0,0","1,1","2,2"]))
    def fixture(self,rows):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        p=Path(t.name,"readings.csv");p.write_text("x,y\n"+"\n".join(rows)+"\n");return p
if __name__=="__main__":unittest.main()
