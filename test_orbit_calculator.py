import math
import unittest
from orbit_calculator import orbital_parameters


class OrbitCalculatorTests(unittest.TestCase):
    def test_400_km_values_are_plausible(self):
        result = orbital_parameters(400)
        self.assertAlmostEqual(result["circular_speed_km_s"], 7.67, delta=0.05)
        self.assertGreater(result["circular_period_min"], 80)
        self.assertLess(result["circular_period_min"], 100)

    def test_escape_speed_is_sqrt_two_times_circular(self):
        result = orbital_parameters(550)
        ratio = result["escape_speed_km_s"] / result["circular_speed_km_s"]
        self.assertAlmostEqual(ratio, math.sqrt(2), places=10)

    def test_higher_altitude_has_lower_circular_speed(self):
        low = orbital_parameters(200)
        high = orbital_parameters(1000)
        self.assertGreater(low["circular_speed_km_s"], high["circular_speed_km_s"])

    def test_negative_altitude_rejected(self):
        with self.assertRaises(ValueError):
            orbital_parameters(-1)

    def test_infinite_altitude_rejected(self):
        with self.assertRaises(ValueError):
            orbital_parameters(float("inf"))


if __name__ == "__main__":
    unittest.main()
