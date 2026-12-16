# SPDX-License-Identifier: MIT
import json
import sys


def solve(data):
    if type(data) is not list or len(data) != 3:
        raise ValueError()
    budget, floor, steps = data
    if type(floor) is not int or floor < 0:
        raise ValueError()
    if type(steps) is not list or not steps or type(budget) is not int or not 0 <= budget <= len(steps):
        raise ValueError()
    prefixes = [0] * (budget+1)
    intervals = [0] * (budget+1)
    initial = [0] * (budget+1)
    capacity = [0] * (budget+1)
    from itertools import chain
    for step in chain(steps, [[0, floor]]):
        if type(step) is not list or len(step) != 2:
            raise ValueError()
        if any(type(x) is not int or x < 0 for x in step):
            raise ValueError()
        supply, load = step
        for b in range(budget, -1, -1):
            prefix = prefixes[b] + load - supply
            interval = max(0, intervals[b] + load - supply)
            if b:
                prefix = max(prefix, prefixes[b-1] + load)
                interval = max(interval, intervals[b-1] + load)
            prefixes[b] = prefix
            intervals[b] = interval
            initial[b] = max(initial[b], prefix)
            capacity[b] = max(capacity[b], interval)
    return [[s, c] for s, c in zip(initial, capacity)]


if __name__ == "__main__":
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra", file=sys.stderr)
    try:
        print(json.dumps(solve(json.load(sys.stdin))))
    except (ValueError, TypeError, RecursionError):
        sys.exit(2)
