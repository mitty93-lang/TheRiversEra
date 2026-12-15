# SPDX-License-Identifier: MIT
"""Certify the maximum constant demand in an ideal bounded reservoir."""
import json
import sys

def solve(data):
    capacity,initial,steps=data
    if type(capacity) is not int or type(initial) is not int or not 0<=initial<=capacity:
        raise ValueError("invalid reservoir")
    if type(steps) is not list or not steps or any(type(x) is not int for x in steps):
        raise ValueError("expected nonempty integer schedule")

    def simulate(demand):
        energy=initial
        start=0
        available=initial
        minimum=initial
        for index,change in enumerate(steps,1):
            energy+=change-demand
            available+=change
            if energy<0:
                return {"start":start,"end":index,"available":available,
                        "demand":demand,"required":(index-start)*demand}
            if energy>capacity:
                energy=available=capacity
                start=index
            minimum=min(energy,minimum)
        return minimum

    witness=simulate(0)
    if isinstance(witness,dict):
        return {"ceiling":None,"first_infeasible":witness}
    low,high=0,initial+steps[0]+1
    while high-low>1:
        mid=(low+high)//2
        if isinstance(simulate(mid),dict):
            high=mid
        else:
            low=mid
    return {"ceiling":low,"minimum_stored_at_ceiling":simulate(low),
            "first_infeasible":simulate(high)}

if __name__=="__main__":
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra",file=sys.stderr)
    try: print(json.dumps(solve(json.load(sys.stdin))))
    except (ValueError,TypeError,OverflowError):sys.exit(2)
