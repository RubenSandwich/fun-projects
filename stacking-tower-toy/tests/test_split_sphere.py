"""Tests for the printable split-sphere variant."""

import sys
import unittest
from pathlib import Path

from build123d import Cylinder, Pos

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from generate_sphere_halves import (
    HALF_HEIGHT,
    PIN_DIAMETER,
    PIN_INSERTION_DEPTH,
    PIN_LENGTH,
    PIN_LOCATIONS,
    SPHERE_DIAMETER,
    make_sphere_halves,
)


class SplitSphereTests(unittest.TestCase):
    """Check the half-sphere sizes and their pin registration geometry."""

    def test_halves_keep_sphere_size_and_alignment_pins_fit(self) -> None:
        """Both halves preserve the source envelope and clear the pins."""
        lower_half, upper_half, pin = make_sphere_halves()

        for half in (lower_half, upper_half):
            self.assertTrue(half.is_valid)
            size = half.bounding_box().size
            self.assertAlmostEqual(size.X, SPHERE_DIAMETER, places=2)
            self.assertAlmostEqual(size.Y, SPHERE_DIAMETER, places=2)
            self.assertAlmostEqual(size.Z, HALF_HEIGHT, places=2)

            for x, y in PIN_LOCATIONS:
                pin_probe = Pos(x, y, PIN_INSERTION_DEPTH / 2) * Cylinder(
                    PIN_DIAMETER / 2,
                    0.1,
                )
                self.assertLess((half & pin_probe).volume, 1e-4)

        pin_size = pin.bounding_box().size
        self.assertAlmostEqual(pin_size.X, PIN_DIAMETER, places=2)
        self.assertAlmostEqual(pin_size.Y, PIN_DIAMETER, places=2)
        self.assertAlmostEqual(pin_size.Z, PIN_LENGTH, places=2)
        mirrored_locations = {
            (round(x, 6), round(-y, 6)) for x, y in PIN_LOCATIONS
        }
        expected_locations = {(round(x, 6), round(y, 6)) for x, y in PIN_LOCATIONS}
        self.assertEqual(mirrored_locations, expected_locations)


if __name__ == "__main__":
    unittest.main()
