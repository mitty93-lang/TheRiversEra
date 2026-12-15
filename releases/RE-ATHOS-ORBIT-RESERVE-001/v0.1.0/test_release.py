# SPDX-License-Identifier: MIT
import itertools
import json
from pathlib import Path
import subprocess
import sys
import unittest
from main import solve

class ReleaseTests(unittest.TestCase):
    def test_published_cli_cases(self):
        for value, expected in json.loads(Path("cases.json").read_text()):
            proc=subprocess.run([sys.executable,"main.py"],input=json.dumps(value),text=True,
                                capture_output=True,timeout=10)
            self.assertIn("Adam Joseph Rivers",proc.stderr)
            if expected is None:
                self.assertEqual(proc.returncode,1)
                self.assertEqual(proc.stdout,"")
            else:
                self.assertEqual(proc.returncode,0)
                self.assertEqual(json.loads(proc.stdout),expected)

    def test_malformed_json(self):
        proc=subprocess.run([sys.executable,"main.py"],input="{",text=True,capture_output=True,timeout=10)
        self.assertEqual(proc.returncode,1)
        self.assertEqual(proc.stdout,"")

    def test_exhaustive_reservoir_oracle(self):
        count=0
        for capacity in range(5):
            for deltas in itertools.product(range(-2,3),repeat=5):
                expected="impossible"
                for start in range(capacity+1):
                    stored=start
                    for delta in deltas:
                        stored=min(capacity,stored+delta)
                        if stored<0: break
                    else:
                        expected=start
                        break
                self.assertEqual(solve([capacity,list(deltas)]),expected)
                count+=1
        self.assertEqual(count,15625)

