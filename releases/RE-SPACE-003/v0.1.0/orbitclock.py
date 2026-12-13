#!/usr/bin/env python3
"""Calculate leading-order relativistic clock shifts for a circular Earth orbit."""
import argparse
import json
import math
from dataclasses import asdict, dataclass

C = 299_792_458.0              # m/s, SI exact
GM = 3.986004418e14             # m³/s², WGS 84
R = 6_378_137.0                 # m, WGS 84 semi-major axis
OMEGA = 7.292115e-5             # rad/s, WGS 84
DAY = 86_400.0                   # s
US_PER_DAY = DAY * 1.0e6
GPS_ALTITUDE_KM = 20_184.0
MAX_ALTITUDE_KM = 100_000.0


@dataclass(frozen=True)
class ClockRates:
    altitude_km: float
    radius_km: float
    ground_reference: str
    orbit_speed_m_s: float
    ground_speed_m_s: float
    orbit_period_minutes: float
    gravitational_fraction: float
    kinematic_fraction: float
    net_fraction: float
    gravitational_us_day: float
    kinematic_us_day: float
    net_us_day: float
    crossover_altitude_km: float


def clock_rates(altitude_km: float, *, rotating_ground: bool = True) -> ClockRates:
    if not 0 < altitude_km <= MAX_ALTITUDE_KM or not math.isfinite(altitude_km):
        raise ValueError(f"altitude must be finite and in (0, {MAX_ALTITUDE_KM:g}] km")
    height = altitude_km * 1000
    radius = R + height
    orbit_speed_sq = GM / radius
    ground_speed = R * OMEGA if rotating_ground else 0.0
    grav = (GM / R) * (height / radius) / C**2
    kinetic = (ground_speed**2 - orbit_speed_sq) / (2 * C**2)
    net = math.fsum((grav, kinetic))
    crossover = (1.5 * GM / (GM / R + ground_speed**2 / 2) - R) / 1000
    return ClockRates(
        altitude_km, radius / 1000,
        "rotating_equator" if rotating_ground else "stationary_surface",
        math.sqrt(orbit_speed_sq), ground_speed,
        2 * math.pi * radius / math.sqrt(orbit_speed_sq) / 60,
        grav, kinetic, net, grav * US_PER_DAY,
        kinetic * US_PER_DAY, net * US_PER_DAY, crossover,
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("altitude_km", type=float, nargs="?", default=GPS_ALTITUDE_KM,
                        help="height above reference radius in km (default: 20184)")
    parser.add_argument("--stationary-ground", action="store_true",
                        help="exclude rotational speed of the reference surface clock")
    args = parser.parse_args(argv)
    try:
        result = clock_rates(args.altitude_km, rotating_ground=not args.stationary_ground)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(asdict(result), indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
