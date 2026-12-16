from fractions import Fraction as F
from itertools import permutations, product
from pathlib import Path
import json
import subprocess
import sys
import unittest

from tetherchains import solve

HERE = Path(__file__).parent

def exhaustive(chains, initial):
    flat = [(i + 1, j + 1) for i, chain in enumerate(chains) for j in range(len(chain))]
    legal = []
    for order in permutations(flat):
        idx = dict(zip(order, range(len(order))))
        if any(idx[i, j-1] > idx[i, j] for i, j in flat if j > 1):
            continue
        force, mass = F(initial), F(0)
        for i, j in order:
            g, w = map(F, chains[i-1][j-1])
            dm = force * w
            mass += dm
            force += g * dm
        legal.append((mass, order, force))
    return min(legal), min(legal, key=lambda z: (-z[0], z[1])), len(legal)

class Chains(unittest.TestCase):
    def test_exact_extrema_and_witnesses(self):
        checks = 0
        for gs in product((-3, 0, 4), repeat=5):
            rows = list(zip(gs, ("1/7", "1/8", "1/7", "1/10", "1/8")))
            chains = [[list(x) for x in rows[:2]],
                      [list(x) for x in rows[2:4]], [list(rows[4])]]
            got = solve({"initial_force": "7/3", "chains": chains})
            low, high, count = exhaustive(chains, "7/3")
            checks += count
            for name, expected in (("minimum", low), ("maximum", high)):
                self.assertEqual(expected[0], F(got[name]["mass"]))
                self.assertEqual(expected[1], tuple(map(tuple, got[name]["order"])))
                self.assertEqual(expected[2], F(got["terminal_force"]))
        self.assertEqual(7290, checks)

    def test_greedy_counterexample(self):
        got = solve({"initial_force": 1, "chains": [[[5,"1/20"],[-10,"1/20"]],[[1,"1/20"]]]})
        self.assertEqual([[1,1],[1,2],[2,1]], got["minimum"]["order"])
        self.assertEqual(F(23,160), F(got["minimum"]["mass"]))
        self.assertEqual(F(57,320), F(got["maximum"]["mass"]))
        force, greedy_mass = F(1), F(0)
        for g in (1, 5, -10):
            added = force / 20
            greedy_mass += added
            force += g * added
        self.assertEqual(F(269,1600), greedy_mass)
        self.assertGreater(greedy_mass, F(got["minimum"]["mass"]))
        self.assertEqual("21/32", got["terminal_force"])

    def test_single_chain_and_tied_segments(self):
        out = solve({"initial_force": 2, "chains": [[[0,"1/2"],[0,"1/2"]],[[0,"1/2"]]]})
        self.assertEqual(out["minimum"], out["maximum"])
        self.assertEqual("3", out["minimum"]["mass"])
        self.assertEqual("2", out["terminal_force"])
        self.assertEqual(6, out["states"])
        lone = solve({"initial_force": 1, "chains": [[[-1,"1/3"],[2,"1/2"]]]})
        self.assertEqual(lone["minimum"], lone["maximum"])
        self.assertEqual("2/3", lone["minimum"]["mass"])

    def test_cli_example(self):
        p = subprocess.run([sys.executable, "-I", "-B", str(HERE/"tetherchains.py"), str(HERE/"EXAMPLE.json")], capture_output=True)
        self.assertEqual(0,p.returncode,p.stderr)
        self.assertEqual(json.loads((HERE/"EXAMPLE-RESULT.json").read_text()), json.loads(p.stdout))

    def test_cli_invalid(self):
        p = subprocess.run([sys.executable, "-I", "-B", str(HERE/"tetherchains.py"), str(HERE/"INVALID.json")], capture_output=True)
        self.assertEqual(2,p.returncode)
        self.assertIn(b"positive mass and tension",p.stderr)

    def test_input_limits(self):
        with self.assertRaisesRegex(ValueError, "grid exceeds"):
            solve({"initial_force":1,"chains":[[[0,1]]*5]*6})
        with self.assertRaisesRegex(ValueError, "expected bounded"):
            solve({"initial_force":1,"chains":[[[False,1]]]})
