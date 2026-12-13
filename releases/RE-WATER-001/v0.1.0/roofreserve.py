#!/usr/bin/env python3
"""Replay the non-potable water budget of a roof-fed storage tank.

Copyright 2026 Synthicsoft Labs LLC.
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
Licensed under MIT.
"""
import argparse
import csv
from dataclasses import asdict, dataclass
from datetime import date
from decimal import Decimal, localcontext
import json
from pathlib import Path
import re
import sys

Z = Decimal(0)
HEADER = ["date", "precip_mm", "demand_l"]
MAX_DAYS = 36_600
DECIMAL = re.compile(r"[0-9]{1,10}(?:\.[0-9]{1,6})?\Z")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")


def decimal_arg(s):
    if not DECIMAL.fullmatch(s):
        raise ValueError(f"expected unsigned decimal with at most six fractional digits: {s[:50]!r}")
    return Decimal(s)


@dataclass(frozen=True)
class Config:
    area: Decimal
    efficiency: Decimal
    capacity: Decimal
    reserve: Decimal
    initial: Decimal
    flush: Decimal
    timing: str

    def validate(self):
        if not Z < self.area <= 1_000_000:
            raise ValueError("roof area must be positive and at most 1,000,000 m²")
        if not Z <= self.efficiency <= 1:
            raise ValueError("collection efficiency must lie between 0 and 1")
        if not Z <= self.reserve <= self.initial <= self.capacity <= 1_000_000_000:
            raise ValueError("require 0 ≤ reserve ≤ initial ≤ capacity ≤ 1,000,000,000 L")
        if not Z <= self.flush <= 1_000_000:
            raise ValueError("wet-day diversion must lie between 0 and 1,000,000 L")
        if self.timing not in {"before", "after"}:
            raise ValueError("collection timing must be before or after demand")


def load(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != HEADER:
            raise ValueError("CSV header must be date,precip_mm,demand_l")
        last = None
        for n, row in enumerate(reader, 1):
            if n > MAX_DAYS:
                raise ValueError(f"maximum {MAX_DAYS} days")
            try:
                if len(row) != 3 or not DATE.fullmatch(row[0]):
                    raise ValueError("expected YYYY-MM-DD and two numeric fields")
                day = date.fromisoformat(row[0])
                if last is not None and (day - last).days != 1:
                    raise ValueError("dates must be unique, ordered and consecutive; enter dry days explicitly")
                rain, demand = map(decimal_arg, row[1:])
                if rain > 10_000 or demand > 1_000_000_000:
                    raise ValueError("daily precipitation or demand exceeds the model input limit")
            except ValueError as exc:
                raise ValueError(f"CSV row {n+1}: {exc}") from exc
            last = day
            yield day, rain, demand


def simulate(days, cfg):
    cfg.validate()
    with localcontext() as context:
        context.prec = 50
        return _simulate(days, cfg)


def _simulate(days, cfg):
    stored = cfg.initial
    rows = []
    total = dict.fromkeys(("gross_l", "collection_loss_l", "diverted_l", "captured_l",
                           "overflow_l", "demand_l", "served_l", "unmet_l"), Z)
    dry_run = longest_run = shortages = 0
    for day, rain, demand in days:
        start = stored
        gross = rain * cfg.area
        after_loss = gross * cfg.efficiency
        lost = gross - after_loss
        diverted = min(after_loss, cfg.flush)
        captured = after_loss - diverted
        if cfg.timing == "before":
            overflow = max(Z, stored + captured - cfg.capacity)
            stored = stored + captured - overflow
            served = min(demand, stored - cfg.reserve)
            stored -= served
        else:
            served = min(demand, stored - cfg.reserve)
            stored -= served
            overflow = max(Z, stored + captured - cfg.capacity)
            stored = stored + captured - overflow
        unmet = demand - served
        if start + gross != stored + lost + diverted + overflow + served:
            raise ArithmeticError(f"water balance failed on {day}")
        values = dict(gross_l=gross, collection_loss_l=lost, diverted_l=diverted, captured_l=captured,
                      overflow_l=overflow, demand_l=demand, served_l=served, unmet_l=unmet)
        for key, val in values.items():
            total[key] += val
        shortages += int(unmet > Z)
        dry_run = dry_run + 1 if unmet > Z else 0
        longest_run = max(longest_run, dry_run)
        rows.append(dict(date=str(day), precip_mm=rain, start_l=start, end_l=stored, **values))
    if not rows:
        raise ValueError("provide at least one day")
    residual = cfg.initial + total["gross_l"] - (
        stored + total["collection_loss_l"] + total["diverted_l"] + total["overflow_l"] + total["served_l"]
    )
    return dict(schema_version=1, assumptions=asdict(cfg), days=len(rows), start_l=cfg.initial, end_l=stored,
                days_with_shortfall=shortages, longest_shortfall_run_days=longest_run,
                balance_residual_l=residual, totals=total, daily=rows)


def encode(value):
    if isinstance(value, Decimal):
        return format(value, "f")
    raise TypeError(f"unexpected object: {type(value)}")


def main(argv=None):
    tool = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    tool.add_argument("profile", type=Path)
    for flag in ("area", "capacity"):
        tool.add_argument("--" + flag, required=True)
    for flag, default in (("efficiency", "0.8"), ("reserve", "0"), ("initial", None), ("flush", "0")):
        tool.add_argument("--" + flag, default=default)
    tool.add_argument("--timing", choices=("before", "after"), default="before")
    tool.add_argument("--summary", action="store_true")
    args = tool.parse_args(argv)
    try:
        model = Config(*(decimal_arg(s) for s in (
            args.area, args.efficiency, args.capacity, args.reserve,
            args.initial if args.initial is not None else args.reserve, args.flush)), args.timing)
        result = simulate(load(args.profile), model)
        if args.summary:
            del result["daily"]
        print(json.dumps(result, default=encode, indent=2))
        return 0
    except (ValueError, OSError, csv.Error, ArithmeticError) as exc:
        print(f"roofreserve: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
