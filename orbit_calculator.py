#!/usr/bin/env python3
"""Idealised Earth-orbit calculator for learning and classroom use."""
import argparse
import math

EARTH_MU = 3.986004418e14  # m^3/s^2
EARTH_MEAN_RADIUS_M = 6_371_000.0


def orbital_parameters(altitude_km: float) -> dict:
    """Return idealised circular/escape parameters for altitude above Earth.

    altitude_km is altitude above the mean Earth radius, not distance from
    Earth's centre. The model assumes a spherical Earth and two-body gravity.
    """
    if not math.isfinite(altitude_km) or altitude_km < 0:
        raise ValueError("Altitude must be a finite, non-negative number.")
    radius_m = EARTH_MEAN_RADIUS_M + altitude_km * 1000.0
    circular_speed = math.sqrt(EARTH_MU / radius_m)
    escape_speed = math.sqrt(2.0 * EARTH_MU / radius_m)
    period_s = 2.0 * math.pi * math.sqrt(radius_m**3 / EARTH_MU)
    return {
        "altitude_km": altitude_km,
        "radius_km": radius_m / 1000.0,
        "circular_speed_km_s": circular_speed / 1000.0,
        "escape_speed_km_s": escape_speed / 1000.0,
        "circular_period_min": period_s / 60.0,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calculate idealised orbital speeds and period for Earth."
    )
    parser.add_argument("altitude_km", type=float,
                        help="Altitude above Earth's mean surface in km")
    args = parser.parse_args()
    try:
        result = orbital_parameters(args.altitude_km)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Idealised Earth orbit at {result['altitude_km']:.1f} km altitude")
    print(f"Orbital radius:         {result['radius_km']:.1f} km")
    print(f"Circular speed:         {result['circular_speed_km_s']:.3f} km/s")
    print(f"Escape speed:           {result['escape_speed_km_s']:.3f} km/s")
    print(f"Circular period:        {result['circular_period_min']:.2f} minutes")
    print("\nAssumptions: spherical Earth, two-body gravity, circular-orbit period.")
    print("Not suitable for mission design or operational flight decisions.")


if __name__ == "__main__":
    main()
