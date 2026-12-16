# SPDX-License-Identifier: MIT
import json
import sys


def solve(data):
    if type(data) is not list or len(data) != 3:
        raise ValueError()
    budget, capacity, steps = data
    if type(capacity) is not int or capacity < 0 or type(steps) is not list or not steps:
        raise ValueError()
    if type(budget) is not int or not 0 <= budget <= len(steps):
        raise ValueError()
    impossible = capacity + 1
    required = [0] * (budget+1)
    for step in reversed(steps):
        if type(step) is not list or len(step) != 2:
            raise ValueError()
        if any(type(x) is not int or x < 0 for x in step):
            raise ValueError()
        supply, load = step
        for losses in range(budget, -1, -1):
            if required[losses] == impossible:
                continue
            need = max(0, required[losses] + load - supply)
            if losses:
                need = max(need, required[losses-1] + load)
            required[losses] = min(impossible, need)
    return [None if need == impossible else need for need in required]


if __name__ == "__main__":
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra", file=sys.stderr)
    try:
        print(json.dumps(solve(json.load(sys.stdin))))
    except (ValueError, TypeError, RecursionError):
        sys.exit(2)
