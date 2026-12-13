#!/usr/bin/env python3
"""Compute soil core bulk density and water content from weighed samples."""
# SPDX-License-Identifier: MIT
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import argparse
import csv
import io
import json
import math
from pathlib import Path
import sys

COLUMNS = ("core","group","volume_cm3","wet_soil_g","dry_soil_g",
           "subsample_wet_soil_g","subsample_dry_soil_g","particle_density_g_cm3")
MAX_BYTES = 2_000_000
LIMIT = 5_000


def measure(text, name, optional=False):
    if optional and not text.strip():
        return None
    value = float(text)
    if not math.isfinite(value) or not 1e-9 <= value <= 1e9:
        raise ValueError(f"{name} must be a positive finite value")
    return value


def sample(row, water_density):
    core, group = row["core"].strip(), row["group"].strip()
    if not core or not group or len(core) > 120 or len(group) > 120:
        raise ValueError("core and group must contain 1–120 characters")
    wet = measure(row["wet_soil_g"], "wet soil mass")
    volume = measure(row["volume_cm3"], "core volume")
    dry = measure(row["dry_soil_g"], "dry soil mass", True)
    sub_wet = measure(row["subsample_wet_soil_g"], "wet subsample mass", True)
    sub_dry = measure(row["subsample_dry_soil_g"], "dry subsample mass", True)
    particle = measure(row["particle_density_g_cm3"], "particle density", True)
    if dry is not None:
        if sub_wet is not None or sub_dry is not None:
            raise ValueError("choose whole-core or subsample input, not both")
        mode = "whole_core"
    else:
        if sub_wet is None or sub_dry is None or not sub_dry <= sub_wet <= wet:
            raise ValueError("supply both subsample masses, with dry <= wet <= core wet")
        dry = wet * (sub_dry / sub_wet)
        mode = "subsample_inferred"
    if dry > wet:
        raise ValueError("dry soil mass exceeds wet soil mass")
    water = wet - dry
    water_volume = water / water_density
    water_fraction = water_volume / volume
    bulk = dry / volume
    if water_fraction > 1+1e-12:
        raise ValueError("water volume exceeds the core volume")
    pore_fraction = air_fraction = None
    flags = []
    if particle is not None:
        if bulk > particle:
            raise ValueError("dry bulk density exceeds particle density")
        pore_fraction = 1 - bulk / particle
        air_fraction = pore_fraction - water_fraction
        if air_fraction < -1e-12:
            flags.append("water_exceeds_inferred_pore_space")
            air_fraction = None
        elif air_fraction < 0:
            air_fraction = 0.0
    return {"core":core,"group":group,"method":mode,"volume_cm3":volume,
            "wet_soil_g":wet,"dry_soil_g":dry,"water_g":water,"water_cm3":water_volume,
            "bulk_density_g_cm3":bulk,"gravimetric_water_g_g":water/dry,
            "volumetric_water_cm3_cm3":water_fraction,"porosity_fraction":pore_fraction,
            "air_filled_porosity_fraction":air_fraction,"flags":flags}


def analyze(raw, water_density=1.0):
    reader = csv.DictReader(io.StringIO(raw, newline=""), strict=True)
    if reader.fieldnames != list(COLUMNS):
        raise ValueError("use the exact template CSV columns in order")
    items, by_group, seen = [], {}, set()
    for row in reader:
        if len(items) == LIMIT:
            raise ValueError("at most 5,000 samples are supported")
        if None in row or any(v is None for v in row.values()):
            raise ValueError(f"line {reader.line_num}: missing or extra CSV field")
        try:
            item = sample(row,water_density)
            if item["core"] in seen:
                raise ValueError("duplicate core ID")
        except ValueError as exc:
            raise ValueError(f"line {reader.line_num}: {exc}") from exc
        items.append(item)
        seen.add(item["core"])
        by_group.setdefault(item["group"],[]).append(item)
    if not items:
        raise ValueError("supply at least one soil core")
    summary = []
    for group, cores in sorted(by_group.items()):
        volume = math.fsum(x["volume_cm3"] for x in cores)
        dry = math.fsum(x["dry_soil_g"] for x in cores)
        water = math.fsum(x["water_g"] for x in cores)
        summary.append({"group":group,"cores":len(cores),"volume_cm3":volume,
                        "pooled_bulk_density_g_cm3":dry/volume,
                        "pooled_gravimetric_water_g_g":water/dry,
                        "pooled_volumetric_water_cm3_cm3":water/water_density/volume,
                        "flagged_cores":sum(bool(x["flags"]) for x in cores)})
    return {"schema":1,"water_density_g_cm3":water_density,"samples":items,"groups":summary}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv",type=Path)
    p.add_argument("--water-density",default="1.0",help="water density in g per cubic centimetre")
    a = p.parse_args(argv)
    try:
        density = measure(a.water_density,"water density")
        if not 0.9 <= density <= 1.1:
            raise ValueError("water density outside 0.9–1.1 g/cm³")
        with a.csv.open("rb") as stream:
            raw = stream.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:
            raise ValueError("CSV exceeds 2 MB")
        result = analyze(raw.decode("utf-8-sig"),density)
    except (OSError,ValueError,csv.Error) as exc:
        print("Unable to calculate cores:",exc,file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,allow_nan=False))
    return int(any(row["flags"] for row in result["samples"]))


if __name__ == "__main__":
    raise SystemExit(main())
