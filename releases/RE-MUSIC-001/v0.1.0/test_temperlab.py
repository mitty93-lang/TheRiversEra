# SPDX-License-Identifier: MIT
import csv,io,json,math,subprocess,sys
import unittest
from decimal import Decimal as D
from fractions import Fraction as F
from temperlab import compare,parsed

def calc(rows,ds=(12,),root="440"):
    return compare(rows,list(ds),D(root))["systems"]
HEADER="label,numerator,denominator\n"

class TemperTests(unittest.TestCase):
    def test_midi_a4_and_octaves(self):
        r=calc({"lower":F(1,2),"A4":F(1),"A5":F(2)})[0]["intervals"]
        self.assertEqual([x["tempered_hz"] for x in r],["220.000000000","440.000000000","880.000000000"])
        self.assertEqual([x["step"] for x in r],[-12,0,12])
    def test_unsw_fifth(self):
        r=calc({"fifth":F(3,2)})[0]["intervals"][0]
        self.assertEqual(r["step"],7)
        self.assertEqual(r["target_hz"],"660.000000000")
        self.assertAlmostEqual(float(r["signed_error_cents"]),-1.955,places=3)
    def test_unsw_third(self):
        r=calc({"third":F(5,4)},root="880")[0]["intervals"][0]
        self.assertEqual(r["target_hz"],"1100.000000000")
        self.assertAlmostEqual(float(r["signed_error_cents"]),13.686,places=3)
        self.assertAlmostEqual(float(r["tempered_hz"])-1100,8.73,places=2)
    def test_independent_step_enumeration(self):
        rows={str(a):F(a,30) for a in range(10,81)}
        for s in calc(rows,ds=(2,3,7,12,31,53)):
            div=s["divisions"]
            for r,ratio in zip(s["intervals"],rows.values()):
                degree=min(range(-3*div,3*div+1),key=lambda k:abs(math.log2(float(ratio))-(k/div)))
                self.assertEqual(r["step"],degree)
                self.assertAlmostEqual(float(r["tempered_hz"]),440*2**(degree/div),places=7)
    def test_inversion(self):
        rs=calc({"up":F(3,2),"down":F(2,3)},ds=(19,))[0]["intervals"]
        self.assertEqual(D(rs[0]["signed_error_cents"]),-D(rs[1]["signed_error_cents"]))
        self.assertEqual(rs[0]["step"],-rs[1]["step"])
    def test_minimax_and_ties(self):
        self.assertEqual([s["divisions"] for s in calc({"third":F(5,4)},ds=(12,19,31))],[31,19,12])
        self.assertEqual([s["divisions"] for s in calc({"same":F(2)},ds=(53,7,31))],[7,31,53])
    def test_root_scaling(self):
        a=calc({"fifth":F(3,2)},ds=(53,))[0]["intervals"][0]
        b=calc({"fifth":F(3,2)},ds=(53,),root="880")[0]["intervals"][0]
        self.assertEqual(a["signed_error_cents"],b["signed_error_cents"])
        self.assertLess(abs(2*D(a["tempered_hz"])-D(b["tempered_hz"])),D("0.000000002"))
    def test_invalid_csv(self):
        for txt in ("","bad,3,0\n","bad,9,1\n","bad,1,2,3\n","same,1,1\nsame,1,1\n"):
            with self.subTest(txt=txt),self.assertRaises(ValueError):
                parsed(csv.DictReader(io.StringIO(HEADER+txt)))
    def test_invalid_divisions_and_root(self):
        for ds,root in [((0,),"440"),((257,),"440"),((12,12),"440"),((12,),"0"),((12,),"NaN")]:
            with self.assertRaises(ValueError): calc({"unison":F(1)},ds=ds,root=root)
    def test_cli(self):
        args=[sys.executable,"-B","temperlab.py","example.csv","--divisions","12","19","31"]
        r=json.loads(subprocess.check_output(args))
        self.assertEqual([x["divisions"] for x in r["systems"]],[31,19,12])
        p=subprocess.run(args[:-1]+["12"],capture_output=True)
        self.assertEqual(p.returncode,2)
        self.assertFalse(p.stdout)
