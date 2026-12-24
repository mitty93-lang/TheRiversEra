import json
from pathlib import Path
import subprocess
import sys
import unittest
from domino import solve


def count(board):
    return int(solve({"board":board})["complete_tilings"])


def brute(free):
    if not free:
        return 1
    x,y=min(free)
    return sum(brute(free-{(x,y),p}) for p in ((x+1,y),(x,y+1),(x-1,y),(x,y-1)) if p in free)


class Tests(unittest.TestCase):
    def test_exhaustive_blocked_3x3(self):
        cells=[(x,y) for y in range(3) for x in range(3)]
        for mask in range(512):
            free={p for i,p in enumerate(cells) if mask>>i&1}
            rows=["".join("." if (x,y) in free else "#" for x in range(3)) for y in range(3)]
            self.assertEqual(count(rows),brute(free))
    def test_known_rectangle(self):
        self.assertEqual(count(["...."]*4),36)
        self.assertEqual(count(["........"]*8),12988816)
    def test_two_by_n_reference(self):
        a,b=1,1
        for n in range(1,65):
            self.assertEqual(count(["."*n]*2),b)
            a,b=b,a+b
    def test_odd_and_empty(self):
        self.assertEqual(count([".","#"]),0)
        self.assertEqual(count(["##"]),1)
        self.assertEqual(count([".#","#."]),0)
    def test_invalid(self):
        for b in ([],[".##",".."],["..","x."],["."*9]*9,[[".","."]]):
            with self.assertRaises(ValueError): count(b)
    def test_actual_cli(self):
        d=Path(__file__).parent
        r=subprocess.check_output([sys.executable,str(d/"domino.py"),str(d/"example.json")])
        self.assertEqual(json.loads(r),json.loads((d/"EXPECTED.json").read_text()))

if __name__=="__main__":
    unittest.main()
