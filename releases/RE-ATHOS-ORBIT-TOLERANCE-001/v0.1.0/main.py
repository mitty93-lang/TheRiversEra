# SPDX-License-Identifier: MIT
import json
import sys


def solve(data):
    if type(data) is not list or len(data) != 3:
        raise ValueError()
    initial, capacity, steps = data
    if type(initial) is not int or type(capacity) is not int or not 0 <= initial <= capacity:
        raise ValueError()
    if type(steps) is not list or not steps:
        raise ValueError()
    demand_sum = [0]
    for step in steps:
        if type(step) is not list or len(step) != 2:
            raise ValueError()
        if any(type(x) is not int or x < 0 for x in step):
            raise ValueError()
        demand_sum.append(demand_sum[-1] + step[1])
    size = len(steps)
    required = [0] * (size + 1)
    for i in reversed(range(size)):
        generation, demand = steps[i]
        required[i] = max(0, required[i+1] + demand - generation)
        if required[i] > capacity:
            return [-1, []]
    if initial < required[0]:
        return [-1, []]
    energy, end = initial, 1
    duration, witness = size, []
    for start, (generation, demand) in enumerate(steps):
        end = max(end, start + 1)
        while end <= size and demand_sum[end] - demand_sum[start] + required[end] <= energy:
            end += 1
        if end > size:
            break
        if end - start <= duration:
            duration, witness = end - start - 1, [start, end]
        energy = min(capacity, energy + generation - demand)
    return [duration, witness]


if __name__ == "__main__":
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra", file=sys.stderr)
    try:
        print(json.dumps(solve(json.load(sys.stdin))))
    except (ValueError, TypeError, RecursionError):
        sys.exit(2)
