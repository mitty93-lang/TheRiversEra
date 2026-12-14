# SPDX-License-Identifier: MIT
import csv,io,itertools,json,subprocess,sys,unittest
from fractions import Fraction as F
from monofit import certificate,fit,output,parse

def data(vals,weights=None):
    return [(str(i),F(y),F(w)) for i,(y,w) in enumerate(zip(vals,weights or (1,)*len(vals)))]

def exhaustive(xs,direction):
    # Independent global partition oracle, no adjacent merging or residual certificate.
    candidates=[]
    for mask in range(1<<(len(xs)-1)):
        cuts=[0]+[i for i in range(1,len(xs)) if mask&(1<<(i-1))]+[len(xs)]
        fitv=[]
        for a,b in zip(cuts,cuts[1:]):
            s=xs[a:b]
            mean=sum(y*w for _,y,w in s)/sum(w for _,_,w in s)
            fitv+=[mean]*(b-a)
        if fitv==sorted(fitv,reverse=direction=="down"):
            candidates.append((sum(w*(y-z)**2 for (_,y,w),z in zip(xs,fitv)),fitv))
    return min(candidates)[1]

class MonoTests(unittest.TestCase):
    def test_weighted_closed_form(self):
        x=data([10,8,11,10],[1,3,1,1])
        a,b=fit(x)
        self.assertEqual(a,[F(17,2)]*2+[F(21,2)]*2)
        self.assertEqual(output(x,"up")["weighted_squared_error_decimal"],"3.50")
        self.assertEqual([r[3] for r in b],[4,2])
    def test_exhaustive_small_profiles(self):
        for v in itertools.product(range(-1,2),repeat=4):
            x=data(v,[1,2,1,3])
            for d in ("up","down"):
                y,_=fit(x,d)
                self.assertEqual(y,exhaustive(x,d))
                self.assertTrue(certificate(x,y,d))
    def test_certifier_detects_perturbations(self):
        x=data([3,1,5])
        a,_=fit(x)
        self.assertTrue(certificate(x,a,"up"))
        self.assertFalse(certificate(x,[F(1),F(2),F(6)],"up"))
        self.assertFalse(certificate(x,[F(2),F(3),F(4)],"up"))
    def test_reverse_order_duality(self):
        x=data([8,9,-2,0,4],[2,3,7,1,1])
        a,_=fit(x,"down")
        b,_=fit(list(reversed(x)),"up")
        self.assertEqual(a,list(reversed(b)))
    def test_equal_means_merge(self):
        a,b=fit(data([1,1,3,3,3]))
        self.assertEqual([z[:2] for z in b],[(0,2),(2,5)])
    def test_positive_weight_scale_invariance(self):
        a,_=fit(data([3,0,4,1],[1,2,3,4]))
        b,_=fit(data([3,0,4,1],[11,22,33,44]))
        self.assertEqual(a,b)
    def test_fraction_not_rounded(self):
        a=output(data([1,0],[1,2]),"up")
        self.assertEqual(a["rows"][0]["fitted_exact"],"1/3")
    def test_single_and_long_descending(self):
        self.assertEqual(fit(data([7]))[0],[7])
        x=data(list(range(5000,0,-1)))
        f,b=fit(x)
        self.assertEqual(len(b),1)
        self.assertEqual(f[0],F(5001,2))
        self.assertTrue(certificate(x,f,"up"))
    def test_malformed_inputs(self):
        h="point,observed,weight\n"
        for s in ("","a,1,0\n","a,NaN,1\n","a,1,-1\n","a,1,1\na,2,1\n","a,1,1,extra\n"):
            with self.assertRaises(ValueError): parse(csv.DictReader(io.StringIO(h+s)))
    def test_cli(self):
        p=[sys.executable,"-B","monofit.py","example.csv"]
        a=json.loads(subprocess.check_output(p))
        self.assertEqual(a["optimality_certificate"],"exact")
        self.assertEqual(a["rows"][0]["fitted_exact"],"17/2")
        b=json.loads(subprocess.check_output(p+["--direction","down"]))
        self.assertEqual(b["direction"],"down")
