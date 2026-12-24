import itertools,json,subprocess,sys,unittest
from fractions import Fraction as F
from pathlib import Path
from matrix_workbook import solve
from test_matrixlab import determinant,rank_reference
def product(a,b):
    return [[sum(F(x)*F(y) for x,y in zip(r,c)) for c in zip(*b)] for r in a]
class Workbook(unittest.TestCase):
 def test_exhaustive_exact(self):
    for cells in itertools.product((-1,0,1),repeat=4):
        a=[list(cells[:2]),list(cells[2:])];res=solve({"matrix":a,"rhs":[[1,0],[0,1]]})
        self.assertEqual(F(res["determinant"]),determinant(a));self.assertEqual(res["rank"],rank_reference(a))
        self.assertEqual(product(res["row_transform"],a),[[F(x) for x in row] for row in res["rref"]])
        if res["inverse"] is not None:self.assertEqual(product(a,res["inverse"]),[[1,0],[0,1]])
        for r in res["systems"]:
            q=r["column"];rhs=[int(i==q) for i in range(2)]
            if r["status"]=="inconsistent":
                self.assertEqual(product([r["left_witness"]],a),[[0,0]])
                self.assertNotEqual(sum(F(x)*y for x,y in zip(r["left_witness"],rhs)),0)
            else:self.assertEqual(product(a,[[x] for x in r["particular"]]),[[x] for x in rhs])
 def test_affine_and_inconsistent(self):
    r=solve(json.loads(Path("workbook-example.json").read_text()))
    self.assertEqual((r["rank"],r["nullity"],r["left_nullity"]),(2,2,1))
    self.assertEqual([x["status"] for x in r["systems"]],["affine","inconsistent"])
    self.assertEqual(len(r["left_nullspace"]),1)
 def test_rectangular_and_zero(self):
    self.assertEqual(solve({"matrix":[[0,0],[0,0],[0,0]]})["left_nullity"],3)
    r=solve({"matrix":[["1/2","2"],["1/4","3"]],"rhs":[["1"],["2"]]})
    self.assertEqual(r["determinant"],"1");self.assertEqual(r["systems"][0]["status"],"unique")
 def test_bad(self):
    for obj in ({"matrix":[["1e99999999"]]},{"matrix":[[True]]},{"matrix":[[1]],"rhs":[[1],[2]]},{"matrix":[["1/0"]]},{"matrix":[[1],[1,2]]}):
        with self.assertRaises((ValueError,ZeroDivisionError)):solve(obj)
 def test_cli(self):
    r=subprocess.check_output([sys.executable,"-B","matrix_workbook.py","workbook-example.json"])
    self.assertEqual(r,Path("WORKBOOK-EXPECTED.json").read_bytes())
