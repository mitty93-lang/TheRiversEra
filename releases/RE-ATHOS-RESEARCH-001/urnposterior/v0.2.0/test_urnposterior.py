import json
from pathlib import Path
import subprocess
import sys
import unittest
from urnposterior import solve,unique
F=json.loads(Path("example.json").read_text())
class Experiment(unittest.TestCase):
    def test_closed_form(self):
        p=solve(F)["posterior"]
        self.assertEqual(p,{"A":"9/10","B":"1/10"})
    def test_predictive_probability(self):
        steps=solve(F)["steps"]
        self.assertEqual([x["evidence_probability"] for x in steps],["1/2","5/8"])
    def test_opposite_observations(self):
        self.assertEqual(solve(dict(F,observations=["red","blue"]))["posterior"],{"A":"1/2","B":"1/2"})
    def test_impossible_no_invented_posterior(self):
        self.assertEqual(solve(dict(F,observations=["red","green"])),dict(status="hold",reason="impossible_observation",step=2))
    def test_bad_priors(self):
        with self.assertRaises(ValueError): solve(dict(F,urns=[dict(F["urns"][0],prior=0),F["urns"][1]]))
    def test_duplicate_json(self):
        with self.assertRaises(ValueError): json.loads('{"x":1,"x":2}',object_pairs_hook=unique)
    def test_cli(self):
        b=[sys.executable,"-B","urnposterior.py"]
        for name,code in (("example.json",0),("impossible.json",1)):
            self.assertEqual(subprocess.run(b+[name],capture_output=True).returncode,code)
