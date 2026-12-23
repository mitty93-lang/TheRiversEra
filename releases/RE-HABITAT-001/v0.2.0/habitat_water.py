#!/usr/bin/env python3
"""HabitatWater: reproducible closed-loop water budgeting by daily mass balance."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation, localcontext
import json

D = Decimal
ZERO = D("0")
ONE = D("1")

@dataclass(frozen=True)
class Config:
    days: int = 30
    crew: int = 4
    per_crew: Decimal = D("3.785411784")
    potable_capacity: Decimal = D("160")
    initial_potable: Decimal = D("120")
    reserve: Decimal = D("30")
    waste_capacity: Decimal = D("80")
    initial_waste: Decimal = ZERO
    capture: Decimal = ONE
    yield_fraction: Decimal = D(".98")
    throughput: Decimal = D("30")
    outages: tuple[tuple[int, int], ...] = ()
    deliveries: tuple[tuple[int, Decimal], ...] = ()

    def validate(self):
        if type(self.days) is not int or not 1 <= self.days <= 10000:
            raise ValueError("days must be 1–10,000")
        if type(self.crew) is not int or not 1 <= self.crew <= 10000:
            raise ValueError("crew must be 1–10,000")
        for name in ("per_crew", "potable_capacity", "initial_potable", "reserve",
                     "waste_capacity", "initial_waste", "throughput"):
            v = getattr(self, name)
            if not isinstance(v, D) or not v.is_finite() or not ZERO <= v <= D("1e9"):
                raise ValueError(f"{name} must be finite and 0–1e9 L")
        if not ZERO < self.per_crew or not ZERO < self.potable_capacity:
            raise ValueError("daily crew demand and potable capacity must be positive")
        if max(self.initial_potable, self.reserve) > self.potable_capacity:
            raise ValueError("initial potable volume and reserve must fit the potable tank")
        if self.initial_waste > self.waste_capacity:
            raise ValueError("initial wastewater must fit the wastewater tank")
        for name, v in [("capture", self.capture), ("yield fraction", self.yield_fraction)]:
            if not isinstance(v, D) or not v.is_finite() or not ZERO <= v <= ONE:
                raise ValueError(f"{name} must be a fraction 0–1")
        for start, end in self.outages:
            if not 1 <= start <= end <= self.days:
                raise ValueError("outages must fall within simulated days")
        for day, v in self.deliveries:
            if not 1 <= day <= self.days or not v.is_finite() or not ZERO <= v <= D("1e9"):
                raise ValueError("deliveries require a simulated day and finite 0–1e9 L")

def simulate(c):
    c.validate()
    outages = set()
    for a, b in c.outages:
        outages.update(range(a, b + 1))
    with localcontext() as ctx:
        ctx.prec = 42
        scheduled = {}
        for day, v in c.deliveries:
            scheduled[day] = scheduled.get(day, ZERO) + v
        p, w = c.initial_potable, c.initial_waste
        demand = c.per_crew * c.crew
        ledger, delivered, losses, unserved = [], ZERO, ZERO, ZERO
        peak_error = ZERO
        for day in range(1, c.days + 1):
            start = p + w
            q = min(w, c.throughput) if day not in outages else ZERO
            w -= q
            recovered = q * c.yield_fraction
            brine = q - recovered
            incoming = scheduled.get(day, ZERO)
            p += recovered + incoming
            spill_p = max(ZERO, p - c.potable_capacity)
            p -= spill_p
            supplied = min(demand, p)
            p -= supplied
            capture = supplied * c.capture
            unrecovered = supplied - capture
            w += capture
            spill_w = max(ZERO, w - c.waste_capacity)
            w -= spill_w
            out = brine + unrecovered + spill_p + spill_w
            error = abs(start + incoming - (p + w + out))
            peak_error = max(peak_error, error)
            if error > D("1e-22"):
                raise ArithmeticError(f"daily mass balance failed on day {day}: {error}")
            delivered += incoming
            losses += out
            unserved += demand - supplied
            ledger.append(dict(day=day, outage=day in outages, delivery_L=incoming, demand_L=demand,
                supplied_L=supplied, unserved_L=demand-supplied, processed_L=q, recovered_L=recovered,
                uncaptured_L=unrecovered, brine_L=brine, potable_overflow_L=spill_p,
                wastewater_overflow_L=spill_w, potable_L=p, wastewater_L=w, reserve_breached=p<c.reserve))
        summary = dict(end_potable_L=p, end_wastewater_L=w,
            min_potable_L=min(c.initial_potable, *(r["potable_L"] for r in ledger)),
            reserve_breached_initially=c.initial_potable<c.reserve,
            first_reserve_breach_day=0 if c.initial_potable<c.reserve else next((r["day"] for r in ledger if r["reserve_breached"]), None),
            first_unserved_day=next((r["day"] for r in ledger if r["unserved_L"]), None),
            unserved_L=unserved, deliveries_L=delivered, total_losses_L=losses,
            max_daily_abs_balance_error_L=peak_error,
            cumulative_abs_balance_error_L=abs(c.initial_potable+c.initial_waste+delivered-p-w-losses))
        return {"summary": summary, "daily": ledger}

def sensitivity(c, demand_lo, demand_hi, recovery_lo, recovery_hi):
    if demand_lo > demand_hi or recovery_lo > recovery_hi:
        raise ValueError("sensitivity lower bounds must not exceed upper bounds")
    return [
        {"per_crew_L": d, "processor_yield": y, **simulate(replace(c, per_crew=d, yield_fraction=y))["summary"]}
        for d in sorted({demand_lo, demand_hi}) for y in sorted({recovery_lo, recovery_hi})
    ]

def integer_pair(value):
    a, b = value.split(":")
    return int(a), int(b)

def delivery(value):
    a, b = value.split(":")
    return int(a), D(b)

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("days", "crew"):
        p.add_argument("--"+name, type=int, default=getattr(Config(),name))
    for name in ("per_crew", "potable_capacity", "initial_potable", "reserve", "waste_capacity",
                 "initial_waste", "capture", "yield_fraction", "throughput"):
        p.add_argument("--"+name.replace("_","-"), type=D, default=getattr(Config(),name))
    p.add_argument("--outage", action="append", default=[], metavar="START:END")
    p.add_argument("--delivery", action="append", default=[], metavar="DAY:LITERS")
    p.add_argument("--sensitivity", nargs=4, type=D, metavar=("DEMAND_LOW","DEMAND_HIGH","YIELD_LOW","YIELD_HIGH"))
    p.add_argument("--daily", action="store_true", help="include the per-day accounting ledger")
    a = p.parse_args(argv)
    try:
        c = Config(**{k:v for k,v in vars(a).items() if k in Config.__dataclass_fields__},
                   outages=tuple(map(integer_pair,a.outage)), deliveries=tuple(map(delivery,a.delivery)))
        report = simulate(c)
        if not a.daily:
            report.pop("daily")
        if a.sensitivity:
            report["sensitivity"] = sensitivity(c,*a.sensitivity)
        print(json.dumps(report, default=lambda v: format(v, "f"), indent=2, sort_keys=True))
    except (ValueError, InvalidOperation, ArithmeticError) as e:
        p.error(str(e))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
