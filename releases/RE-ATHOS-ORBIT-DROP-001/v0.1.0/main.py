# SPDX-License-Identifier: MIT
import json
import sys


def solve(steps):
    if type(steps) is not list or not steps:
        raise ValueError()
    deficit = largest = reserve = 0
    for step in steps:
        if type(step) is not list or len(step) != 2:
            raise ValueError()
        if any(type(x) is not int or x < 0 for x in step):
            raise ValueError()
        generation, demand = step
        deficit += demand - generation
        largest = max(largest, generation)
        reserve = max(reserve, deficit + largest)
    return reserve


if __name__ == "__main__":
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra", file=sys.stderr)
    try:
        print(json.dumps(solve(json.load(sys.stdin))))
    except (ValueError, TypeError, RecursionError):
        sys.exit(2)
