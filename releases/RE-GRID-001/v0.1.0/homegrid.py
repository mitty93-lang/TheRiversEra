#!/usr/bin/env python3
"""HomeGrid Replay: audit energy balance in an islanded household scenario.
SPDX-License-Identifier: MIT
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""
import argparse
import csv
import json
import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

HEADER = ["interval", "hours", "demand_kwh", "generation_kwh"]


def bounded(name, value, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{name} must be a finite number in [{low}, {high}]")
    return value


@dataclass(frozen=True)
class Interval:
    interval: str
    hours: float
    demand_kwh: float
    generation_kwh: float


@dataclass(frozen=True)
class Battery:
    capacity: float
    reserve: float
    initial: float
    charge_kw: float
    discharge_kw: float
    charge_eff: float
    discharge_eff: float

    def validate(self):
        bounded("capacity", self.capacity, 0, 1e7)
        bounded("reserve", self.reserve, 0, self.capacity)
        bounded("initial", self.initial, self.reserve, self.capacity)
        for key in ("charge_kw", "discharge_kw"):
            bounded(key, getattr(self, key), 0, 1e7)
        for key in ("charge_eff", "discharge_eff"):
            bounded(key, getattr(self, key), .000001, 1)
        return self


def read_profile(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, strict=True)
        if next(reader, None) != HEADER:
            raise ValueError("CSV header must be " + ",".join(HEADER))
        for i, row in enumerate(reader, 2):
            if len(row) != 4:
                raise ValueError(f"row {i} needs four columns")
            try:
                yield Interval(row[0], *(float(s) for s in row[1:]))
            except ValueError as exc:
                raise ValueError(f"row {i} contains an invalid numeric field") from exc


def simulate(intervals, model):
    b = model.validate()
    rows, names, soc = [], set(), b.initial
    for x in intervals:
        if len(rows) == 100000:
            raise ValueError("profile exceeds 100,000 intervals")
        if not isinstance(x.interval, str) or not x.interval.strip() or len(x.interval) > 100 or x.interval in names:
            raise ValueError("interval labels must be nonempty, distinct, and at most 100 characters")
        names.add(x.interval)
        h = bounded("hours", x.hours, .000001, 744)
        d = bounded("demand_kwh", x.demand_kwh, 0, 1e7)
        g = bounded("generation_kwh", x.generation_kwh, 0, 1e7)
        direct = min(d, g)
        surplus, deficit = g-direct, d-direct
        before = soc
        charge = min(surplus, b.charge_kw*h, max(0, b.capacity-soc)/b.charge_eff)
        served = min(deficit, b.discharge_kw*h, max(0, soc-b.reserve)*b.discharge_eff)
        soc = min(b.capacity, max(b.reserve, math.fsum([soc, charge*b.charge_eff, -served/b.discharge_eff])))
        loss = charge*(1-b.charge_eff) + served*(1/b.discharge_eff-1)
        spill, unmet = surplus-charge, deficit-served
        residual = math.fsum([g, before, -soc, -spill, -(direct+served), -loss])
        if abs(residual) > 1e-9*max(1, g, before, soc):
            raise ArithmeticError(f"energy balance failed in interval {x.interval!r}")
        rows.append({
            **asdict(x), "direct_kwh": direct, "charge_ac_kwh": charge,
            "discharge_ac_kwh": served, "curtailed_kwh": spill,
            "unmet_kwh": unmet, "baseline_unmet_kwh": deficit,
            "conversion_loss_kwh": loss, "stored_start_kwh": before,
            "stored_end_kwh": soc, "balance_residual_kwh": residual,
        })
    if not rows:
        raise ValueError("at least one interval is required")
    total = {key: math.fsum(r[key] for r in rows) for key in
             ("demand_kwh", "generation_kwh", "curtailed_kwh", "unmet_kwh",
              "baseline_unmet_kwh", "conversion_loss_kwh")}
    total["avoided_unmet_kwh"] = total["baseline_unmet_kwh"] - total["unmet_kwh"]
    total["final_stored_kwh"] = soc
    total["balance_residual_kwh"] = math.fsum(r["balance_residual_kwh"] for r in rows)
    total["max_abs_interval_residual_kwh"] = max(abs(r["balance_residual_kwh"]) for r in rows)
    return {"schema_version": 1, "assumptions": asdict(b), "totals": total, "intervals": rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("profile", type=Path)
    p.add_argument("--capacity", type=float, default=10, help="stored kWh")
    p.add_argument("--reserve", type=float, default=2, help="stored kWh")
    p.add_argument("--initial", type=float, default=None, help="stored kWh; default: reserve")
    p.add_argument("--charge-kw", type=float, default=3, help="AC input power ceiling")
    p.add_argument("--discharge-kw", type=float, default=3, help="AC output power ceiling")
    p.add_argument("--charge-eff", type=float, default=math.sqrt(.85))
    p.add_argument("--discharge-eff", type=float, default=math.sqrt(.85))
    p.add_argument("--summary", action="store_true", help="omit per-interval ledger")
    a = p.parse_args(argv)
    config = Battery(a.capacity, a.reserve, a.reserve if a.initial is None else a.initial,
                     a.charge_kw, a.discharge_kw, a.charge_eff, a.discharge_eff)
    try:
        out = simulate(read_profile(a.profile), config)
        if a.summary:
            del out["intervals"]
        print(json.dumps(out, allow_nan=False, indent=2))
        return 0
    except (ValueError, UnicodeError, OSError, ArithmeticError, csv.Error) as exc:
        print(f"homegrid: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
