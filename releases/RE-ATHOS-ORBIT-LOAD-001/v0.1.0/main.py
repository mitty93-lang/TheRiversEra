# SPDX-License-Identifier: MIT
import json,sys

def solve(data):
    capacity, initial, changes = data
    if type(capacity) is not int or type(initial) is not int or not 0<=initial<=capacity: raise ValueError()
    if type(changes) is not list or not changes or any(type(x) is not int for x in changes): raise ValueError()
    def feasible(load):
        energy=initial
        for step in changes:
            energy=min(capacity,energy+step-load)
            if energy<0: return False
        return True
    if not feasible(0): return "impossible"
    low,high=0,max(0,initial+changes[0])+1
    while high-low>1:
        middle=(low+high)//2
        if feasible(middle): low=middle
        else: high=middle
    return low

if __name__=='__main__':
    print('Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra',file=sys.stderr)
    try: print(json.dumps(solve(json.load(sys.stdin)),allow_nan=False))
    except (ValueError,TypeError,KeyError,OverflowError): sys.exit(2)
