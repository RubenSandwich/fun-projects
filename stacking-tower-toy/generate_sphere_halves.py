from __future__ import annotations

import math
from pathlib import Path

from build123d import Align, Box, Cylinder, Part, Pos, Rot

from generate_models import export_model, revolved_part, sphere_profile

PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR / "models" / "split_sphere"

SPHERE_DIAMETER = 60.0
SPHERE_HEIGHT = 57.0
HALF_HEIGHT = SPHERE_HEIGHT / 2

PIN_COUNT = 3
PIN_PATTERN_RADIUS = 10.0
PIN_DIAMETER = 3.0
PIN_HOLE_CLEARANCE = 0.4
PIN_HOLE_DIAMETER = PIN_DIAMETER + PIN_HOLE_CLEARANCE
PIN_INSERTION_DEPTH = 5.0
PIN_LENGTH = 2 * PIN_INSERTION_DEPTH
HOLE_CUTTER_OVERLAP = 0.1

PIN_LOCATIONS = tuple(
    (
        PIN_PATTERN_RADIUS * math.cos(math.radians(angle)),
        PIN_PATTERN_RADIUS * math.sin(math.radians(angle)),
    )
    for angle in (0, 120, 240)
)


def cut_alignment_holes(half: Part) -> Part:
    """Cut three blind pin holes into a hemisphere's flat print face."""
    drilled_half = half
    for x, y in PIN_LOCATIONS:
        cutter = Pos(x, y, -HOLE_CUTTER_OVERLAP) * Cylinder(
            PIN_HOLE_DIAMETER / 2,
            PIN_INSERTION_DEPTH + HOLE_CUTTER_OVERLAP,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        drilled_half = drilled_half - cutter

    if not drilled_half.is_valid:
        raise ValueError("Alignment holes produced an invalid sphere half")
    return drilled_half


def make_sphere_halves() -> tuple[Part, Part, Part]:
    """Build two flat-side-down sphere halves and one alignment pin."""
    sphere = revolved_part(sphere_profile(SPHERE_DIAMETER, SPHERE_HEIGHT))
    sphere_size = sphere.bounding_box().size
    expected_size = (SPHERE_DIAMETER, SPHERE_DIAMETER, SPHERE_HEIGHT)
    if any(
        not math.isclose(actual, expected, abs_tol=0.01)
        for actual, expected in zip(
            (sphere_size.X, sphere_size.Y, sphere_size.Z),
            expected_size,
        )
    ):
        raise ValueError(f"Source sphere has unexpected dimensions: {sphere_size}")

    lower_clip = Box(
        SPHERE_DIAMETER * 2,
        SPHERE_DIAMETER * 2,
        HALF_HEIGHT,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    upper_clip = Pos(0, 0, HALF_HEIGHT) * lower_clip
    lower_hemisphere = sphere & lower_clip
    upper_hemisphere = sphere & upper_clip

    lower_for_printing = Pos(0, 0, HALF_HEIGHT) * Rot(180, 0, 0) * lower_hemisphere
    upper_for_printing = Pos(0, 0, -HALF_HEIGHT) * upper_hemisphere
    lower_for_printing = cut_alignment_holes(lower_for_printing)
    upper_for_printing = cut_alignment_holes(upper_for_printing)

    pin = Cylinder(
        PIN_DIAMETER / 2,
        PIN_LENGTH,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    return lower_for_printing, upper_for_printing, pin


def main() -> None:
    """Export the split sphere and its alignment pin to a separate directory."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    lower_half, upper_half, pin = make_sphere_halves()
    export_model(
        lower_half,
        OUTPUT_DIR / "04_blue_sphere_lower_half.stl",
        HALF_HEIGHT,
    )
    export_model(
        upper_half,
        OUTPUT_DIR / "04_blue_sphere_upper_half.stl",
        HALF_HEIGHT,
    )
    export_model(pin, OUTPUT_DIR / "sphere_alignment_pin.stl", PIN_LENGTH)
    print(
        f"Created two {SPHERE_DIAMETER:.0f} mm sphere halves and one "
        f"{PIN_DIAMETER:.1f} x {PIN_LENGTH:.1f} mm alignment pin in {OUTPUT_DIR}"
    )
    print(f"Print {PIN_COUNT} alignment pins.")


if __name__ == "__main__":
    main()
