"""Exhaustively compare OrbitCapacity to forward simulation."""
from itertools import product
from pathlib import Path
import runpy
solve=runpy.run_path(str(Path(__file__).with_name("main.py")))["solve"]
count=0
for initial in range(5):
    for demand in range(3):
        for steps in product(range(-2,3),repeat=5):
            upper=initial+sum(max(0,x-demand) for x in steps)
            expected="impossible"
            for capacity in range(initial,upper+1):
                energy=initial
                for change in steps:
                    energy=min(capacity,energy+change-demand)
                    if energy<0:
                        break
                else:
                    expected=capacity
                    break
            assert solve([initial,demand,list(steps)])==expected
            count+=1
print(f"{count} capacity-oracle cases passed")
