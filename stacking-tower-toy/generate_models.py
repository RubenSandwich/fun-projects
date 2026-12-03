from __future__ import annotations

import math
from pathlib import Path

from build123d import (
    Axis,
    BuildPart,
    BuildSketch,
    Compound,
    Part,
    Plane,
    Polygon,
    Pos,
    export_stl,
    revolve,
)

Point2 = tuple[float, float]

PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR / "models"
HOLE_RADIUS = 3.1
EDGE_CHAMFER = 1.2
BASE_RADIUS = 34.0
DOWEL_DIAMETER = 6.0
INCLUDE_DOWELS_IN_ASSEMBLY = False


def revolved_part(profile: list[Point2]) -> Part:
    """Revolve a radius/height polygon into a solid about the Z axis."""
    with BuildPart() as part:
        with BuildSketch(Plane.XZ):
            Polygon(*profile, align=None)
        revolve(axis=Axis.Z)
    if not part.part.is_valid or part.part.volume <= 0:
        raise ValueError("Revolved profile did not produce a valid solid")
    return part.part


def beveled_profile(
    bottom_radius: float,
    top_radius: float,
    height: float,
) -> list[Point2]:
    """Return a revolvable profile for a beveled, through-bored piece."""
    return [
        (bottom_radius - EDGE_CHAMFER, 0),
        (bottom_radius, EDGE_CHAMFER),
        (top_radius, height - EDGE_CHAMFER),
        (top_radius - EDGE_CHAMFER, height),
        (HOLE_RADIUS + EDGE_CHAMFER, height),
        (HOLE_RADIUS, height - EDGE_CHAMFER),
        (HOLE_RADIUS, EDGE_CHAMFER),
        (HOLE_RADIUS + EDGE_CHAMFER, 0),
    ]


def sphere_profile(width: float, height: float) -> list[Point2]:
    """Return a sampled spherical profile with a chamfered axial bore."""
    outer_radius = width / 2
    half_height = height / 2
    hole_mouth_radius = HOLE_RADIUS + EDGE_CHAMFER
    end_angle = math.asin(hole_mouth_radius / outer_radius)
    z_at_hole = half_height * (1 - math.cos(end_angle))
    profile = []

    for step in range(65):
        angle = end_angle + (math.pi - 2 * end_angle) * step / 64
        radius = outer_radius * math.sin(angle)
        z = half_height * (1 - math.cos(angle)) - z_at_hole
        profile.append((radius, z))

    actual_height = profile[-1][1]
    scale = height / actual_height
    profile = [(radius, z * scale) for radius, z in profile]
    profile.extend(
        (
            (HOLE_RADIUS, height - EDGE_CHAMFER),
            (HOLE_RADIUS, EDGE_CHAMFER),
        )
    )
    return profile


def dowel_profile(length: float) -> list[Point2]:
    """Return a solid dowel profile with the original end chamfers."""
    if length <= 2 * EDGE_CHAMFER:
        raise ValueError("Dowel length must exceed twice the chamfer size")

    radius = DOWEL_DIAMETER / 2
    end_radius = radius - EDGE_CHAMFER
    return [
        (0, 0),
        (end_radius, 0),
        (radius, EDGE_CHAMFER),
        (radius, length - EDGE_CHAMFER),
        (end_radius, length),
        (0, length),
    ]


def top_red_profile(height: float) -> list[Point2]:
    """Return a tapered top piece with a shallow, rounded crown."""
    shoulder_radius = 7.7
    top_red_top_chamfer = 2.0
    shoulder_height = height - top_red_top_chamfer
    crown_center_radius = shoulder_radius - EDGE_CHAMFER
    crown_center_height = shoulder_height
    crown = []
    for step in range(1, 9):
        angle = math.pi * step / 16
        crown.append(
            (
                crown_center_radius + EDGE_CHAMFER * math.cos(angle),
                crown_center_height + top_red_top_chamfer * math.sin(angle),
            )
        )
    return [
        (8.1, 0),
        (8.8, 0.8),
        (shoulder_radius, shoulder_height),
        *crown,
        (HOLE_RADIUS + EDGE_CHAMFER, height),
        (HOLE_RADIUS, height - EDGE_CHAMFER),
        (HOLE_RADIUS, EDGE_CHAMFER),
        (HOLE_RADIUS + EDGE_CHAMFER, 0),
    ]


PARTS: list[tuple[str, float, list[Point2]]] = [
    ("01_top_red", 37, top_red_profile(37)),
    ("02_natural_wood", 37, beveled_profile(10.5, 9.0, 37)),
    (
        "03_red_cylinder",
        37,
        beveled_profile(16.5, 16.5, 37),
    ),
    ("04_blue_sphere", 57, sphere_profile(60, 57)),
    ("05_yellow_frustum", 37, beveled_profile(15, 12.5, 37)),
    ("06_orange_frustum", 37, beveled_profile(16.2, 15, 37)),
    ("07_purple_frustum", 37, beveled_profile(18, 16.2, 37)),
    ("08_green_frustum", 37, beveled_profile(20.5, 18, 37)),
    (
        "09_blue_base",
        24,
        beveled_profile(BASE_RADIUS, BASE_RADIUS, 24),
    ),
]

DOWEL_SEGMENTS: tuple[tuple[str, float, float], ...] = (
    ("dowel_lower", 116.5, 0),
    ("dowel_middle", 84, 116.5),
    ("dowel_upper", 84, 200.5),
)


def export_model(part: Part | Compound, path: Path, expected_height: float) -> None:
    """Export a model as STL and verify its dimensions."""
    actual_height = part.bounding_box().size.Z
    if not math.isclose(actual_height, expected_height, abs_tol=0.01):
        raise ValueError(
            f"{path.stem} has unexpected height: {actual_height:.2f} mm"
        )
    if not export_stl(part, path, tolerance=0.05, angular_tolerance=0.05):
        raise RuntimeError(f"Could not export {path}")


def main() -> None:
    """Generate the toy parts, dowels, and assembly as STL models."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    generated_parts: list[tuple[str, float, Part]] = []
    total_height = 0.0

    for name, height, profile in PARTS:
        part = revolved_part(profile)
        export_model(part, OUTPUT_DIR / f"{name}.stl", height)
        generated_parts.append((name, height, part))
        total_height += height
        print(f"{name}.stl: {height:.1f} mm high")

    if not math.isclose(total_height, 340, abs_tol=0.01):
        raise ValueError(f"Stack height is {total_height:.1f} mm, expected 340 mm")

    dowels: list[tuple[str, float, float, Part]] = []
    for name, length, z_offset in DOWEL_SEGMENTS:
        dowel = revolved_part(dowel_profile(length))
        export_model(dowel, OUTPUT_DIR / f"{name}.stl", length)
        dowels.append((name, length, z_offset, dowel))
        print(f"{name}.stl: {DOWEL_DIAMETER:.1f} mm diameter, {length:.1f} mm long")

    assembly_parts = []
    z_offset = 0.0
    for _, height, part in reversed(generated_parts):
        assembly_parts.append(Pos(0, 0, z_offset) * part)
        z_offset += height
    if INCLUDE_DOWELS_IN_ASSEMBLY:
        assembly_parts.extend(
            Pos(0, 0, z_offset) * part
            for _, _, z_offset, part in dowels
        )

    assembly = Compound(children=assembly_parts)
    export_model(
        assembly,
        OUTPUT_DIR / "stacking_tower_toy_assembled.stl",
        total_height,
    )
    print(f"Created {OUTPUT_DIR.name}/stacking_tower_toy_assembled.stl")


if __name__ == "__main__":
    main()
