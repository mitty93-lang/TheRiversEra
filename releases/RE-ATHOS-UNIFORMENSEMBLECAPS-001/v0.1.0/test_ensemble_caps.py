from fractions import Fraction as F
from itertools import product
import json,subprocess,sys,unittest
from ensemble_caps import solve
class T(unittest.TestCase):
    def test_independent_one_dimensional_integrals(self):
        n=0
        for a,b,w,v,p,e in product(range(3),range(3),range(1,4),range(1,4),("0","1/3","1"),("0","1/5","2")):
            d=solve([[(a,a+w)],[(b,b+v)]],p,e,15)
            L,U=[F(d[k]["threshold"]) for k in ("lower","upper")]
            self.assertLessEqual(U-L,F(max(a+w,b+v)-min(a,b),2**15))
            for k,t in [("lower",L),("upper",U)]:
                probs=[];ex=[]
                for x,y in [(a,a+w),(b,b+v)]:
                    l=max(x,min(y,t))
                    probs.append(F(y-l,y-x))
                    ex.append(((y-t)**2-(l-t)**2)/F(2*(y-x)) if t<y else F(0))
                q=d[k]
                self.assertEqual([q["max_probability"],q["max_expected_excess"]],[str(max(probs)),str(max(ex))])
                self.assertEqual(q["probability_witnesses"],[i for i,r in enumerate(probs) if r==max(probs)])
                self.assertEqual(q["expected_excess_witnesses"],[i for i,r in enumerate(ex) if r==max(ex)])
                self.assertEqual(bool(q["violations"]),max(probs)>F(p) or max(ex)>F(e))
            self.assertFalse(d["upper"]["violations"])
            if L<U:self.assertTrue(d["lower"]["violations"])
            n+=1
        self.assertEqual(n,729)
    def test_cli_distinct_witnesses(self):
        q=json.loads(subprocess.check_output([sys.executable,"-I","-B","ensemble_caps.py","EXAMPLE.json"]))["upper"]
        self.assertEqual((q["threshold"],q["max_probability"],q["max_expected_excess"]),("3/4","23/32","25/64"))
        self.assertEqual((q["probability_witnesses"],q["expected_excess_witnesses"]),([1],[0]))
if __name__=="__main__":unittest.main()
