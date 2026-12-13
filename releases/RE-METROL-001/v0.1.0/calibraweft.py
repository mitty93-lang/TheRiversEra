#!/usr/bin/env python3
"""Compose an offline first-order measurement uncertainty budget."""
# SPDX-License-Identifier: MIT
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import argparse
import json
import math
from pathlib import Path
import statistics
import sys

LIMIT = 1_000_000
EPS = 1e-12


def number(value, key):
    if type(value) not in (int, float):
        raise ValueError(f"{key} must be a finite number")
    value = float(value)
    if not math.isfinite(value) or abs(value) > 1e75 or (value != 0 and abs(value) < 1e-75):
        raise ValueError(f"{key} must be finite and use a sensible scale")
    return value


def component(row):
    if not isinstance(row, dict):
        raise ValueError("each component must be an object")
    label = row.get("id")
    if not isinstance(label, str) or not label.strip() or len(label) > 80:
        raise ValueError("component id must contain 1–80 characters")
    c = number(row.get("sensitivity"), "sensitivity")
    mode = row.get("mode")
    if mode == "standard":
        value = number(row.get("u"), "u")
        if value < 0:
            raise ValueError("standard uncertainty cannot be negative")
        estimate, uncertainty, dof = None, value, None
    elif mode == "rectangular":
        value = number(row.get("half_width"), "half width")
        if value < 0:
            raise ValueError("half width cannot be negative")
        estimate, uncertainty, dof = None, value / math.sqrt(3), None
    elif mode == "repeat":
        raw = row.get("values")
        if not isinstance(raw, list) or not 2 <= len(raw) <= 10_000:
            raise ValueError("repeat values require 2–10,000 readings")
        data = [number(x, "reading") for x in raw]
        estimate, uncertainty, dof = (statistics.mean(data),
                                      statistics.stdev(data) / math.sqrt(len(data)),
                                      len(data) - 1)
    else:
        raise ValueError("mode must be standard, rectangular, or repeat")
    return {"id": label, "mode": mode, "sensitivity": c, "mean": estimate,
            "degrees_of_freedom": dof, "standard_uncertainty": uncertainty,
            "weighted_standard_uncertainty": c * uncertainty}


def factor(matrix):
    n = len(matrix)
    root = [[0.0] * n for _ in range(n)]
    for j in range(n):
        diag = matrix[j][j] - math.fsum(root[j][k] ** 2 for k in range(j))
        if diag < -EPS:
            raise ValueError("correlations are not jointly feasible")
        pivot = math.sqrt(max(diag, 0.0))
        root[j][j] = pivot
        for i in range(j+1, n):
            residual = matrix[i][j] - math.fsum(root[i][k] * root[j][k] for k in range(j))
            if pivot == 0:
                if abs(residual) > EPS:
                    raise ValueError("correlations are not jointly feasible")
            else:
                root[i][j] = residual / pivot
    return root


def calculate(doc):
    if not isinstance(doc, dict) or not isinstance(doc.get("unit"),str) or not doc["unit"].strip() or len(doc["unit"]) > 80:
        raise ValueError("unit must contain 1–80 characters")
    base = number(doc.get("estimate"), "estimate")
    coverage = number(doc.get("coverage_factor",2), "coverage factor")
    if not 0 < coverage <= 100:
        raise ValueError("coverage factor must be positive and at most 100")
    source = doc.get("components")
    if not isinstance(source,list) or not 1 <= len(source) <= 64:
        raise ValueError("specify between 1 and 64 components")
    rows = [component(row) for row in source]
    names = {row["id"]: i for i,row in enumerate(rows)}
    if len(names) != len(rows):
        raise ValueError("duplicate component id")
    size = len(rows)
    corr = [[float(i == j) for j in range(size)] for i in range(size)]
    pairs = doc.get("correlations",[])
    if not isinstance(pairs,list) or len(pairs) > size * (size - 1) // 2:
        raise ValueError("invalid correlation list")
    seen = set()
    for pair in pairs:
        if not isinstance(pair,list) or len(pair) != 3:
            raise ValueError("correlation must contain two component ids and rho")
        a,b,rho = pair
        if not isinstance(a,str) or not isinstance(b,str) or a not in names or b not in names or a == b:
            raise ValueError("invalid correlation pair")
        i,j = sorted((names[a],names[b]))
        r = number(rho,"correlation")
        if (i,j) in seen or abs(r) > 1:
            raise ValueError("duplicate correlation pair or rho outside [-1, 1]")
        seen.add((i,j))
        corr[i][j] = corr[j][i] = r
    root = factor(corr)
    weighted = [r["weighted_standard_uncertainty"] for r in rows]
    norm = math.hypot(*(math.fsum(root[i][k] * weighted[i] for i in range(k,size)) for k in range(size)))
    independent = math.hypot(*weighted)
    expanded = coverage * norm
    return {"schema": 1, "estimate": base, "unit": doc["unit"],
            "standard_uncertainty": norm, "independent_standard_uncertainty": independent,
            "coverage_factor": coverage, "expanded_uncertainty": expanded,
            "expanded_interval": [base-expanded,base+expanded],
            "components": rows, "specified_correlation_pairs": len(seen)}


def unique(pairs):
    out = {}
    for key,value in pairs:
        if key in out:
            raise ValueError("duplicate JSON field")
        out[key] = value
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("budget",type=Path)
    a = p.parse_args(argv)
    try:
        with a.budget.open("rb") as f:
            raw = f.read(LIMIT+1)
        if len(raw)>LIMIT:
            raise ValueError("budget exceeds 1 MB")
        result = calculate(json.loads(raw,object_pairs_hook=unique))
    except (OSError,ValueError,OverflowError,RecursionError) as e:
        print("Unable to calculate budget:",e,file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
