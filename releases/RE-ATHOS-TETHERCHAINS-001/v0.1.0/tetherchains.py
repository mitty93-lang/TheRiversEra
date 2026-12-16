"""Exact mass extrema for ideal tether segments with disjoint precedence chains."""
from fractions import Fraction
from itertools import product
from math import prod
from pathlib import Path
import json
import sys

MAX_STATES = 50_000

def rational(value):
    if type(value) not in (int, str) or len(str(value)) > 20:
        raise ValueError("expected bounded rational")
    q = Fraction(value)
    if abs(q) > 10**6:
        raise ValueError("rational magnitude exceeds limit")
    return q

def solve(spec):
    if not isinstance(spec, dict) or set(spec) != {"initial_force", "chains"}:
        raise ValueError("expected initial_force and chains")
    initial = rational(spec["initial_force"])
    chains = spec["chains"]
    if initial <= 0 or not isinstance(chains, list) or not 1 <= len(chains) <= 6:
        raise ValueError("initial force or chain count outside limit")
    factors, weights = [], []
    for chain in chains:
        if not isinstance(chain, list) or not chain or len(chain) > 24:
            raise ValueError("expected nonempty bounded chain")
        p, w = [Fraction(1)], []
        for row in chain:
            if not isinstance(row, list) or len(row) != 2:
                raise ValueError("expected acceleration and mass coefficient")
            g, coef = map(rational, row)
            if coef <= 0 or 1 + g * coef <= 0:
                raise ValueError("each segment must preserve positive mass and tension")
            p.append(p[-1] * (1 + g * coef))
            w.append(coef)
        factors.append(p)
        weights.append(w)
    last = tuple(map(len, weights))
    if sum(last) > 24 or prod(x + 1 for x in last) > MAX_STATES:
        raise ValueError("precedence grid exceeds limit")

    origin = (0,) * len(last)
    known = {origin: ((Fraction(0), ()), (Fraction(0), ()))}
    for state in product(*(range(n + 1) for n in last)):
        if state == origin:
            continue
        lower, upper = [], []
        for i, at in enumerate(state):
            if at == 0:
                continue
            prev = state[:i] + (at - 1,) + state[i+1:]
            force = initial * prod(row[k] for row, k in zip(factors, prev))
            cost = force * weights[i][at - 1]
            segment = (i + 1, at)
            lo, hi = known[prev]
            lower.append((lo[0] + cost, lo[1] + (segment,)))
            upper.append((hi[0] + cost, hi[1] + (segment,)))
        known[state] = min(lower), min(upper, key=lambda z: (-z[0], z[1]))
    lo, hi = known[last]
    return {
        "minimum": {"mass": str(lo[0]), "order": [list(s) for s in lo[1]]},
        "maximum": {"mass": str(hi[0]), "order": [list(s) for s in hi[1]]},
        "terminal_force": str(initial * prod(row[n] for row, n in zip(factors, last))),
        "states": len(known),
    }

def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError("provide one JSON file")
        with Path(sys.argv[1]).open("rb") as file:
            raw = file.read(8193)
        if len(raw) > 8192:
            raise ValueError("input exceeds 8 KiB")
        print(json.dumps(solve(json.loads(raw)), indent=2))
        return 0
    except (OSError, ValueError, TypeError, ZeroDivisionError, RecursionError) as err:
        print(f"TetherChains: {err}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
