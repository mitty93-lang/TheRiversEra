# SPDX-License-Identifier: MIT
import json
import sys


def solve(data):
    if type(data) is not list or len(data) != 3:
        raise ValueError()
    budget, runlimit, steps = data
    if type(runlimit) is not int or runlimit < 0:
        raise ValueError()
    if type(steps) is not list or not steps or type(budget) is not int or not 0 <= budget <= 10000:
        raise ValueError()
    initial = [0]*(budget+1)
    capacity = [0]*(budget+1)
    states = {(0,0): (0,0)}
    for step in steps:
        if type(step) is not list or len(step) != 4:
            raise ValueError()
        if any(type(x) is not int or x < 0 for x in step[:3]):
            raise ValueError()
        supply, load, floor, modes = step
        if type(modes) is not list:
            raise ValueError()
        for mode in modes:
            if type(mode) is not list or len(mode) != 2:
                raise ValueError()
            weight, residual = mode
            if type(weight) is not int or weight <= 0 or type(residual) is not int or not 0 <= residual <= supply:
                raise ValueError()
        following = {}
        choices = [(0,supply)] + modes
        for (run,used),(prefix,interval) in states.items():
            for weight,residual in choices:
                length = run+1 if weight else 0
                b = used+weight
                if length > runlimit or b > budget:
                    continue
                p = prefix+load-residual
                q = max(0,interval+load-residual)
                a,c = following.get((length,b),(p,q))
                following[length,b] = max(a,p),max(c,q)
                initial[b] = max(initial[b],p+floor)
                capacity[b] = max(capacity[b],q+floor)
        states = following
    for b in range(1,budget+1):
        initial[b] = max(initial[b],initial[b-1])
        capacity[b] = max(capacity[b],capacity[b-1])
    return [list(pair) for pair in zip(initial,capacity)]


if __name__ == "__main__":
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra", file=sys.stderr)
    try:
        print(json.dumps(solve(json.load(sys.stdin))))
    except (ValueError, TypeError, RecursionError):
        sys.exit(2)
