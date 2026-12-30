# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
if __name__ == '__main__':
    import sys
    print('Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY',file=sys.stderr)
import unittest
from itertools import product
from main import solve


def simulate(budget, charge, discharge, steps, pack=1, stock=None, lots=None):
    sizes=dict(zip(sorted({s[6] for s in steps}),pack)) if type(pack) is list else {}
    orders=dict(zip(sorted({s[6] for s in steps}),lots or []))
    inventory=dict(zip(sorted({s[6] for s in steps}),stock or []))
    from fractions import Fraction
    from math import floor, ceil
    scenarios = product(*[[(0,g,0)]+modes for g,d,f,cap,leak,draw,bank,gain,offline,pct,modes in steps])
    costs = [(sum(w for w,g,_ in choices),[g for w,g,_ in choices]) for choices in scenarios if all(not any(v for v,_,_ in choices[i+1:i+1+gap]) for i,(w,_,gap) in enumerate(choices) if w)]
    bound = sum(ceil(Fraction(100*d,discharge))+leak for g,d,f,cap,leak,draw,bank,gain,offline,pct,m in steps)+max(f for g,d,f,cap,leak,draw,bank,gain,offline,pct,m in steps)
    limit=100*bound+max(step[8] for step in steps)
    results=[]
    for b in range(budget+1):
        def survives(initial, capacity):
            for weight, supplies in costs:
                if weight>b:
                    continue
                energy = initial
                for supply, (_,d,f,cap,leak,draw,bank,gain,offline,pct,_) in zip(supplies,steps):
                    if supply >= d:
                        stored = floor(Fraction((supply-d)*charge,100))
                        energy = min(capacity,energy+cap-leak,energy+stored-leak)
                    else:
                        if (d-supply)*100 > discharge*(draw+gain*(max(0,inventory.get(bank,0)+increment[bank]-offline)*pct//100)): return False
                        energy -= leak + ceil(Fraction(100*(d-supply),discharge))
                    if energy<f:
                        return False
            return True
        increment=dict.fromkeys(sorted({s[6] for s in steps}),limit)
        for k in increment:
            size=sizes.get(k,pack)
            increment[k]=0
            while not survives(bound,bound):
                increment[k]+=size if increment[k] else size*orders.get(k,1)
                assert increment[k]<limit+size*orders.get(k,1)
        initial=next(i for i in range(bound+1) if survives(i,bound))
        capacity=next(c for c in range(initial,bound+1) if survives(initial,c))
        results.append([list(increment.values()),initial,capacity])
    return results


class TestModes(unittest.TestCase):
    def test_four_steps(self):
        for v in product(range(3),repeat=8):
            steps=[[v[i],v[i+1],i%3,(i//2)%3,(i//2)%2,2,i%4,1+i//4,i//2%3,60+i*5,[[1,v[i]//2,0],[2,0,2]]] for i in range(0,8,2)]
            self.assertEqual(solve([2,80,75,steps,[2,5],[1,2],[2,3]]),simulate(2,80,75,steps,[2,5],[1,2],[2,3]))
