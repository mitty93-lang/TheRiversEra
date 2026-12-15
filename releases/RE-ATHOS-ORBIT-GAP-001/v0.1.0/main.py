# SPDX-License-Identifier: MIT
import json
import sys


def solve(data):
    if type(data) is not list or len(data) != 2:
        raise ValueError()
    duration, steps = data
    if type(steps) is not list or type(duration) is not int or not 1 <= duration <= len(steps):
        raise ValueError()
    rolling = loss = deficit = reserve = 0
    for i, step in enumerate(steps):
        if type(step) is not list or len(step) != 2:
            raise ValueError()
        if any(type(x) is not int or x < 0 for x in step):
            raise ValueError()
        generation, demand = step
        rolling += generation
        if i >= duration:
            rolling -= steps[i - duration][0]
        loss = max(loss, rolling)
        deficit += demand - generation
        reserve = max(reserve, deficit + loss)
    return reserve


if __name__ == "__main__":
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra", file=sys.stderr)
    try:
        print(json.dumps(solve(json.load(sys.stdin))))
    except (ValueError, TypeError, RecursionError):
        sys.exit(2)
