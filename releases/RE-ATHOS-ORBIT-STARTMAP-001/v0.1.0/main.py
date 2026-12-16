# SPDX-License-Identifier: MIT
import json
import sys


def solve(data):
    if type(data) is not list or len(data) != 3:
        raise ValueError()
    duration, capacity, steps = data
    if type(capacity) is not int or capacity < 0 or type(steps) is not list:
        raise ValueError()
    if type(duration) is not int or not 1 <= duration <= len(steps):
        raise ValueError()
    demands = [0]
    for step in steps:
        if type(step) is not list or len(step) != 2:
            raise ValueError()
        if any(type(x) is not int or x < 0 for x in step):
            raise ValueError()
        demands.append(demands[-1] + step[1])
    size = len(steps)
    required = [None] * size + [0]
    for i in reversed(range(size)):
        generation, demand = steps[i]
        need = max(0, required[i+1] + demand - generation)
        if need > capacity:
            break
        required[i] = need
    full = capacity
    net = reserve = 0
    result = [None] * (size-duration+1)
    for start in range(len(result)):
        end = start + duration
        if required[end] is not None:
            target = demands[end] - demands[start] + required[end]
            if full >= target:
                result[start] = max(reserve, target-net)
        supply, load = steps[start]
        net += supply - load
        reserve = max(reserve, -net)
        full = min(capacity, full + supply - load)
        if full < 0:
            break
    return result


if __name__ == "__main__":
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra", file=sys.stderr)
    try:
        print(json.dumps(solve(json.load(sys.stdin))))
    except (ValueError, TypeError, RecursionError):
        sys.exit(2)
