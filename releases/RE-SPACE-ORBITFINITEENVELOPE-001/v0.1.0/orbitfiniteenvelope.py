"""Exact load-to-storage curve for bounded, complete lossless transitions."""
from fractions import Fraction as F
from heapq import heappop, heappush
import json
from pathlib import Path
import re
import sys


def rational(x):
    if type(x) not in (int, str) or not re.fullmatch(r"[0-9]{1,7}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?", str(x)):
        raise ValueError("expected nonnegative rational")
    return F(x)


def integer(x, lo, hi):
    if type(x) is not int or not lo <= x <= hi:
        raise ValueError(f"expected integer in [{lo}, {hi}]")
    return x


def solve(inp):
    if not isinstance(inp, dict) or set(inp) != {"start", "node_count", "horizon_s", "load_w", "edges"}:
        raise ValueError("expected start, node_count, horizon_s, load_w and edges")
    n = integer(inp["node_count"], 1, 64)
    start = integer(inp["start"], 0, n-1)
    h = integer(inp["horizon_s"], 0, 128)
    load = rational(inp["load_w"])
    if not isinstance(inp["edges"], list) or len(inp["edges"]) > 512:
        raise ValueError("expected at most 512 edges")
    adj = [[] for _ in range(n)]
    for i, edge in enumerate(inp["edges"]):
        if not isinstance(edge, list) or len(edge) != 4:
            raise ValueError("edge must be [source,target,duration_s,generated_j]")
        a, b = (integer(v, 0, n-1) for v in edge[:2])
        t = integer(edge[2], 1, 128)
        g = rational(edge[3])
        adj[a].append((b, t, g, i))

    dist = [h+1] * n
    dist[start] = 0
    todo = [(0, start)]
    while todo:
        d, a = heappop(todo)
        if d != dist[a]:
            continue
        for b, t, _, _ in adj[a]:
            if d+t < dist[b]:
                dist[b] = d+t
                heappush(todo, (d+t, b))

    # table[d][a]: minimum generation for a walk of duration d from a,
    # irrespective of endpoint. Save the exact witness, then filter reach time.
    table = [[(F(0), ())] * n] + [[None] * n for _ in range(h)]
    lines = [(0, F(0), ())]
    for d in range(1, h+1):
        for a, edges in enumerate(adj):
            candidates = ((g+tail[0], (idx,)+tail[1]) for b, t, g, idx in edges
                          if t <= d and (tail := table[d-t][b]) is not None)
            table[d][a] = min(candidates, default=None)
        candidates = (row for a, row in enumerate(table[d]) if row is not None and dist[a]+d <= h)
        best = min(candidates, default=None)
        if best is not None:
            lines.append((d, *best))

    # Increasing slope hull: each record is the first load of its affine piece.
    hull = []
    for d, g, walk in lines:
        cut = None
        while hull:
            _, p, e, _ = hull[-1]
            cut = (g-e)/(d-p)
            if cut > hull[-1][0]:
                break
            hull.pop()
        hull.append((cut if hull else F(0), d, g, walk))
    _, d, g, walk = next(row for row in reversed(hull) if row[0] <= load)
    return {"horizon_s":h, "load_w":str(load), "minimum_usable_capacity_j":str(d*load-g),
            "critical_walk":list(walk), "curve":[
                {"from_load_w":str(c), "duration_s":t, "generated_j":str(e), "walk":list(w)}
                for c,t,e,w in hull]}


def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError("provide a JSON path")
        with Path(sys.argv[1]).open("rb") as src:
            blob = src.read(65537)
        if len(blob) > 65536:
            raise ValueError("input exceeds 64 KiB")
        print(json.dumps(solve(json.loads(blob)), indent=2))
        return 0
    except (ValueError, OSError, RecursionError) as err:
        print(f"orbitfiniteenvelope: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
