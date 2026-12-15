import itertools, unittest
from tankmargin import solve

class TankMargin(unittest.TestCase):
    def test_forward_inventory_oracle(self):
        for flat in itertools.product(range(3),repeat=6):
            rows=[flat[i:i+2] for i in (0,2,4)]
            for reserve in (0,1,2):
                def passes(cap,fill):
                    for supply,demand in rows:
                        fill=min(cap,fill+supply)-demand
                        if fill<reserve:return False
                    return True
                candidates=[(c,f) for c in range(9) for f in range(reserve,c+1) if passes(c,f)]
                v=solve(dict(reserve=reserve,days=[list(r) for r in rows]))
                self.assertEqual((int(v['minimum_capacity_l']),int(v['minimum_starting_fill_l'])),min(candidates))
    def test_fraction(self):
        self.assertEqual(solve(dict(reserve='1/2',days=[['1/4','3/4']]))['minimum_starting_fill_l'],'1')
