# SPDX-License-Identifier: MIT
import json
import sys


from collections import deque


def solve(data):
    if type(data) is not list or len(data) != 2:
        raise ValueError()
    duration, steps = data
    if type(steps) is not list or type(duration) is not int or not 1 <= duration <= len(steps):
        raise ValueError()
    ordinary = deque([0])
    supply_sum = demand_sum = loss = 0
    deficit = initial = interrupted = capacity = 0
    for i, step in enumerate(steps):
        if type(step) is not list or len(step) != 2:
            raise ValueError()
        if any(type(x) is not int or x < 0 for x in step):
            raise ValueError()
        supply, demand = step
        supply_sum += supply
        demand_sum += demand
        if i >= duration:
            supply_sum -= steps[i-duration][0]
            demand_sum -= steps[i-duration][1]
            ordinary.popleft()
        net = demand - supply
        deficit += net
        loss = max(loss, supply_sum)
        initial = max(initial, deficit + loss)
        interrupted = max(interrupted + net, ordinary[0] + demand_sum)
        capacity = max(capacity, interrupted)
        ordinary.append(max(0, ordinary[-1] + net))
    return [initial, capacity]


if __name__ == "__main__":
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra", file=sys.stderr)
    try:
        print(json.dumps(solve(json.load(sys.stdin))))
    except (ValueError, TypeError, RecursionError):
        sys.exit(2)
