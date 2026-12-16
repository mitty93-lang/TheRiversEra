"""Exact first-shortfall risk under declared probabilistic profile switching."""
from collections import defaultdict
from fractions import Fraction as F
import json
from pathlib import Path
import re
import sys


def bounded(x, lower, upper):
    if type(x) is not int or not lower <= x <= upper:
        raise ValueError(f"expected integer in [{lower}, {upper}]")
    return x


def probability(x):
    if type(x) not in (str, int) or not re.fullmatch(r"[0-9]{1,7}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?",str(x)):
        raise ValueError("invalid nonnegative probability")
    return F(x)


def solve(data):
    if not isinstance(data, dict) or set(data) != {"states","start","capacity_j","horizon","transitions"}:
        raise ValueError("expected states, start, capacity_j, horizon and transitions")
    n = bounded(data["states"],1,16)
    start = bounded(data["start"],0,n-1)
    cap = bounded(data["capacity_j"],0,128)
    horizon = bounded(data["horizon"],0,32)
    rows = data["transitions"]
    if not isinstance(rows,list) or len(rows)>96:
        raise ValueError("expected no more than 96 transition rows")
    graph = [[] for _ in range(n)]
    for row in rows:
        if not isinstance(row,list) or len(row)!=4:
            raise ValueError("each transition needs [origin,destination,probability,net_draw_j]")
        a,b = (bounded(v,0,n-1) for v in row[:2])
        p = probability(row[2])
        draw = bounded(row[3],-128,128)
        graph[a].append((b,p,draw))
    if any(sum(p for _,p,_ in group)!=1 for group in graph):
        raise ValueError("outgoing probabilities must sum exactly to 1 at each state")

    live = {(start,cap):F(1)}
    first, loss = [], F(0)
    for _ in range(horizon):
        after = defaultdict(F)
        failed = F(0)
        for (state,stored), weight in live.items():
            for b,p,draw in graph[state]:
                if not p:
                    continue
                mass = weight*p
                remaining = stored-draw
                if remaining < 0:
                    failed += mass
                    loss += mass*(-remaining)
                else:
                    after[b,min(cap,remaining)] += mass
        live = after
        first.append(failed)
    risk = sum(first,F(0))
    survival = sum(live.values(),F(0))
    if risk+survival != 1:
        raise RuntimeError("probability mass not conserved")
    return {
        "first_shortfall_probability_by_step":[str(p) for p in first],
        "shortfall_probability":str(risk),
        "survival_probability":str(survival),
        "expected_first_unserved_j":str(loss),
        "conditional_first_unserved_j":str(loss/risk) if risk else None,
        "survivor_terminal_distribution":[[v,e,str(p)] for (v,e),p in sorted(live.items())],
    }


def main():
    try:
        if len(sys.argv)!=2:
            raise ValueError("provide a JSON path")
        with Path(sys.argv[1]).open("rb") as f:
            raw=f.read(65537)
        if len(raw)>65536:
            raise ValueError("input exceeds 64 KiB")
        print(json.dumps(solve(json.loads(raw)),indent=2))
        return 0
    except (ValueError,OSError,RecursionError) as exc:
        print(f"orbitswitchrisk: {exc}",file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
