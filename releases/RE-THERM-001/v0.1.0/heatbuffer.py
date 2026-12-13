#!/usr/bin/env python3
"""Screen theoretical thermal storage capacity against one day of requested power."""
import argparse
import csv
from dataclasses import dataclass
import io
import json
import math
from pathlib import Path
from typing import List, Tuple

J_PER_WH = 3600.0
MINUTES_PER_DAY = 1440
MAX_INPUT_BYTES = 128_000


def number(value, label, low, high):
    try:
        if isinstance(value, bool):
            raise ValueError
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f"{label} must be a number") from None
    if not math.isfinite(result) or not low <= result <= high:
        raise ValueError(f"{label} must be finite and in [{low:g}, {high:g}]")
    return result


@dataclass(frozen=True)
class Material:
    mass_kg: float
    min_c: float
    transition_c: float
    max_c: float
    solid_cp_j_kg_k: float
    liquid_cp_j_kg_k: float
    latent_j_kg: float

    @classmethod
    def parse(cls, obj):
        limits = {
            "mass_kg": (0.000001, 1e8), "min_c": (-273.15, 1000),
            "transition_c": (-273.15, 1000), "max_c": (-273.15, 1000),
            "solid_cp_j_kg_k": (1, 1e5), "liquid_cp_j_kg_k": (1, 1e5),
            "latent_j_kg": (0, 1e8),
        }
        if not isinstance(obj, dict) or obj.keys() != limits.keys():
            raise ValueError("material JSON must contain exactly the seven documented fields")
        vals = {k: number(obj[k], k, lo, hi) for k, (lo, hi) in limits.items()}
        if not vals["min_c"] < vals["transition_c"] < vals["max_c"]:
            raise ValueError("temperature must satisfy min_c < transition_c < max_c")
        return cls(**vals)

    def components_wh(self):
        mass = self.mass_kg
        return (
            mass * self.solid_cp_j_kg_k * (self.transition_c - self.min_c) / J_PER_WH,
            mass * self.latent_j_kg / J_PER_WH,
            mass * self.liquid_cp_j_kg_k * (self.max_c - self.transition_c) / J_PER_WH,
        )

    def state(self, energy_wh):
        sensible_solid, latent, sensible_liquid = self.components_wh()
        cap = math.fsum((sensible_solid, latent, sensible_liquid))
        if energy_wh <= 0:
            return {"temperature_c": self.min_c, "liquid_fraction": 0.0}
        if energy_wh >= cap:
            return {"temperature_c": self.max_c, "liquid_fraction": 1.0}
        if energy_wh < sensible_solid:
            delta = energy_wh * J_PER_WH / (self.mass_kg * self.solid_cp_j_kg_k)
            return {"temperature_c": self.min_c + delta, "liquid_fraction": 0.0}
        if latent and energy_wh <= sensible_solid + latent:
            return {"temperature_c": self.transition_c,
                    "liquid_fraction": (energy_wh - sensible_solid) / latent}
        delta = (energy_wh - sensible_solid - latent) * J_PER_WH / (
            self.mass_kg * self.liquid_cp_j_kg_k)
        return {"temperature_c": self.transition_c + delta, "liquid_fraction": 1.0}


def parse_schedule(text: str) -> List[Tuple[int, float]]:
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    try:
        if next(reader, None) != ["minutes", "net_w"]:
            raise ValueError("schedule CSV header must be minutes,net_w")
        steps, elapsed = [], 0
        for row in reader:
            if len(row) != 2:
                raise ValueError(f"row {reader.line_num}: expected two columns")
            minutes_f = number(row[0], f"row {reader.line_num} minutes", 1, MINUTES_PER_DAY)
            if not minutes_f.is_integer():
                raise ValueError(f"row {reader.line_num}: use integer minutes")
            minutes = int(minutes_f)
            watts = number(row[1], f"row {reader.line_num} net_w", -1e12, 1e12)
            elapsed += minutes
            if elapsed > MINUTES_PER_DAY:
                raise ValueError("schedule exceeds 1,440 minutes")
            steps.append((minutes, watts))
    except csv.Error as err:
        raise ValueError(f"invalid schedule CSV: {err}") from None
    if elapsed != MINUTES_PER_DAY:
        raise ValueError("schedule must total 1,440 minutes")
    return steps


def run_day(material: Material, schedule: str, initial_wh=0.0):
    solid, latent, liquid = material.components_wh()
    capacity = math.fsum((solid, latent, liquid))
    initial = number(initial_wh, "initial_wh", 0, capacity)
    energy, minute = initial, 0
    rows = []
    for duration, watts in parse_schedule(schedule):
        request = watts * (duration / 60)
        end = min(capacity, max(0.0, energy + request))
        preserved = end - energy
        if request >= 0:
            accepted, delivered = max(0.0, preserved), 0.0
            spill, unmet = max(0.0, request - accepted), 0.0
        else:
            accepted, delivered = 0.0, max(0.0, -preserved)
            spill, unmet = 0.0, max(0.0, -request - delivered)
        rows.append({"start_minute": minute, "end_minute": minute + duration,
                     "net_w": watts, "requested_wh": request,
                     "accepted_charge_wh": accepted, "delivered_wh": delivered,
                     "spill_wh": spill, "unmet_wh": unmet, "end_wh": end,
                     **material.state(end)})
        energy, minute = end, minute + duration
    keys = ("accepted_charge_wh", "delivered_wh", "spill_wh", "unmet_wh")
    totals = {k: math.fsum(row[k] for row in rows) for k in keys}
    return {"capacity_wh": capacity, "capacity_components_wh":
            {"solid_sensible": solid, "latent": latent, "liquid_sensible": liquid},
            "initial_wh": initial, "final_wh": energy, **totals,
            "balance_residual_wh": math.fsum((energy, -initial,
                -totals["accepted_charge_wh"], totals["delivered_wh"])),
            "initial_state": material.state(initial), "final_state": material.state(energy),
            "steps": rows}


def read_text(path):
    with path.open("rb") as f:
        data = f.read(MAX_INPUT_BYTES + 1)
    if len(data) > MAX_INPUT_BYTES:
        raise ValueError("input exceeds the 128,000-byte limit")
    return data.decode("utf-8-sig")


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"material JSON repeats key: {key}")
        result[key] = value
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("material", type=Path, help="UTF-8 material JSON")
    parser.add_argument("schedule", type=Path, help="24-hour UTF-8 power CSV")
    parser.add_argument("--initial-wh", type=float, default=0.0,
                        help="initial storage above min_c reference (default 0)")
    args = parser.parse_args(argv)
    try:
        profile = Material.parse(json.loads(read_text(args.material),
                                            object_pairs_hook=no_duplicate_keys))
        result = run_day(profile, read_text(args.schedule), args.initial_wh)
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
