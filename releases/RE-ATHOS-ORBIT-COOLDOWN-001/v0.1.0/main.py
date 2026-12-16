# SPDX-License-Identifier: MIT
import json
import sys


def solve(data):
    if type(data) is not list or len(data) != 2:
        raise ValueError()
    budget, steps = data
    if type(steps) is not list or not steps or type(budget) is not int or not 0 <= budget <= 10000:
        raise ValueError()
    prefixes = [0] * (budget+1)
    intervals = [0] * (budget+1)
    initial = [0] * (budget+1)
    capacity = [0] * (budget+1)
    normal_prefix = prefixes.copy()
    normal_interval = intervals.copy()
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
        for b in range(budget, -1, -1):
            prefix = prefixes[b] + load - supply
            interval = max(0, intervals[b] + load - supply)
            next_prefix, next_interval = prefix, interval
            for weight, residual in modes:
                if weight > b:
                    continue
                prefix = max(prefix, normal_prefix[b-weight] + load - residual)
                interval = max(interval, normal_interval[b-weight] + load - residual)
            normal_prefix[b], normal_interval[b] = next_prefix, next_interval
            prefixes[b] = prefix
            intervals[b] = interval
            initial[b] = max(initial[b], prefix + floor)
            capacity[b] = max(capacity[b], interval + floor)
    return [[s, c] for s, c in zip(initial, capacity)]


if __name__ == "__main__":
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra", file=sys.stderr)
    try:
        print(json.dumps(solve(json.load(sys.stdin))))
    except (ValueError, TypeError, RecursionError):
        sys.exit(2)
