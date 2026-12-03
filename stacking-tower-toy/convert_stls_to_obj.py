from __future__ import annotations

import math
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TextIO

from build123d import Pos, Shape, export_obj, import_stl

RGB = tuple[int, int, int]

PROJECT_DIR = Path(__file__).resolve().parent
MODEL_DIR = PROJECT_DIR / "models"
OUTPUT_DIR = MODEL_DIR / "colored_objs"

IMAGE_PALETTE: dict[str, RGB] = {
    "base": (0x00, 0x69, 0xA3),
    "green": (0x7A, 0xBD, 0x7D),
    "purple": (0x87, 0x71, 0xA1),
    "orange": (0xF3, 0xB5, 0x00),
    "yellow": (0xF4, 0xDD, 0x00),
    "sphere": (0x66, 0xA9, 0xBE),
    "red_piece": (0xEA, 0x00, 0x00),
    "cream": (0xF4, 0xDF, 0xD2),
    "birch": (0xDC, 0xB5, 0x56),
}

MODEL_MATERIALS = {
    "01_top_red": "red_piece",
    "02_natural_wood": "cream",
    "03_red_cylinder": "red_piece",
    "04_blue_sphere": "sphere",
    "05_yellow_frustum": "yellow",
    "06_orange_frustum": "orange",
    "07_purple_frustum": "purple",
    "08_green_frustum": "green",
    "09_blue_base": "base",
    "dowel_lower": "birch",
    "dowel_middle": "birch",
    "dowel_upper": "birch",
}

ASSEMBLY_ORDER_BOTTOM_TO_TOP = (
    "09_blue_base",
    "08_green_frustum",
    "07_purple_frustum",
    "06_orange_frustum",
    "05_yellow_frustum",
    "04_blue_sphere",
    "03_red_cylinder",
    "02_natural_wood",
    "01_top_red",
)

MODEL_HEIGHTS = {
    "01_top_red": 37.0,
    "02_natural_wood": 37.0,
    "03_red_cylinder": 37.0,
    "04_blue_sphere": 57.0,
    "05_yellow_frustum": 37.0,
    "06_orange_frustum": 37.0,
    "07_purple_frustum": 37.0,
    "08_green_frustum": 37.0,
    "09_blue_base": 24.0,
    "dowel_lower": 116.5,
    "dowel_middle": 84.0,
    "dowel_upper": 84.0,
}

DOWEL_SEGMENTS: tuple[tuple[str, float, float], ...] = (
    ("dowel_lower", 116.5, 0.0),
    ("dowel_middle", 84.0, 116.5),
    ("dowel_upper", 84.0, 200.5),
)
INCLUDE_DOWELS_IN_ASSEMBLY = False


def load_models() -> dict[str, Shape]:
    """Import the source STL files and validate their expected heights."""
    models = {}
    for model_name, expected_height in MODEL_HEIGHTS.items():
        stl_path = MODEL_DIR / f"{model_name}.stl"
        model = import_stl(stl_path)
        actual_height = model.bounding_box().size.Z
        if not math.isclose(actual_height, expected_height, abs_tol=0.01):
            raise ValueError(
                f"{model_name} has unexpected height: {actual_height:.2f} mm"
            )
        models[model_name] = model
    return models


def color_vertex_record(vertex: str, color: RGB) -> str:
    """Append normalized RGB channels using the OBJ XYZRGB extension."""
    coordinates = vertex.split()
    if len(coordinates) != 4:
        raise ValueError(f"Unexpected OBJ vertex record: {vertex!r}")
    red, green, blue = (channel / 255 for channel in color)
    return f"{vertex} {red:.6f} {green:.6f} {blue:.6f}"


def export_colored_model(
    model: Shape,
    obj_path: Path,
    object_name: str,
    color_name: str,
) -> None:
    """Export one model with its vertex color embedded in the OBJ."""
    if not export_obj(model, obj_path, include_uvs=False):
        raise RuntimeError(f"Could not export {obj_path}")

    color = IMAGE_PALETTE[color_name]
    obj_lines = []
    vertex_count = 0
    for line in obj_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("v "):
            line = color_vertex_record(line, color)
            vertex_count += 1
        obj_lines.append(line)
    if vertex_count == 0:
        raise ValueError(f"{obj_path} contains no OBJ vertices")

    obj_path.write_text(
        f"o {object_name}\n" + "\n".join(obj_lines) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def append_obj_geometry(
    output: TextIO,
    temporary_obj: Path,
    group_name: str,
    color_name: str,
    vertex_offset: int,
) -> int:
    """Append XYZRGB vertices and reindexed faces to the assembly OBJ."""
    vertices = []
    faces = []
    for line in temporary_obj.read_text(encoding="utf-8").splitlines():
        if line.startswith("v "):
            vertices.append(line)
        elif line.startswith("f "):
            faces.append(line)
        elif line.startswith(("vt ", "vn ")):
            raise ValueError(
                "build123d OBJ export unexpectedly included UVs or normals"
            )

    if not vertices or not faces:
        raise ValueError(f"{temporary_obj} contains no OBJ mesh geometry")

    output.write(f"\ng {group_name}\n")
    color = IMAGE_PALETTE[color_name]
    for vertex in vertices:
        output.write(f"{color_vertex_record(vertex, color)}\n")

    for face in faces:
        local_indices = face.split()[1:]
        if not local_indices or any("/" in index for index in local_indices):
            raise ValueError(f"{temporary_obj} has an unsupported face record")
        indices = [int(index) for index in local_indices]
        if any(index < 1 or index > len(vertices) for index in indices):
            raise ValueError(f"{temporary_obj} has an invalid vertex index")
        output.write(
            "f " + " ".join(str(vertex_offset + index) for index in indices) + "\n"
        )

    return vertex_offset + len(vertices)


def write_assembled_obj(models: dict[str, Shape]) -> None:
    """Export the stacked parts as one OBJ with per-piece vertex colors."""
    assembly_path = OUTPUT_DIR / "stacking_tower_toy_assembled.obj"
    vertex_offset = 0
    z_offset = 0.0

    with TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        with assembly_path.open("w", encoding="utf-8", newline="\n") as output:
            output.write(
                "o stacking_tower_toy_assembled\ns off\n"
            )

            for model_name in ASSEMBLY_ORDER_BOTTOM_TO_TOP:
                temporary_obj = temp_path / f"{model_name}.obj"
                positioned_model = Pos(0, 0, z_offset) * models[model_name]
                if not export_obj(
                    positioned_model,
                    temporary_obj,
                    include_uvs=False,
                ):
                    raise RuntimeError(f"Could not export {temporary_obj}")
                vertex_offset = append_obj_geometry(
                    output,
                    temporary_obj,
                    model_name,
                    MODEL_MATERIALS[model_name],
                    vertex_offset,
                )
                z_offset += MODEL_HEIGHTS[model_name]

            if INCLUDE_DOWELS_IN_ASSEMBLY:
                for model_name, _, dowel_offset in DOWEL_SEGMENTS:
                    temporary_obj = temp_path / f"{model_name}.obj"
                    positioned_model = Pos(0, 0, dowel_offset) * models[model_name]
                    if not export_obj(
                        positioned_model,
                        temporary_obj,
                        include_uvs=False,
                    ):
                        raise RuntimeError(f"Could not export {temporary_obj}")
                    vertex_offset = append_obj_geometry(
                        output,
                        temporary_obj,
                        model_name,
                        MODEL_MATERIALS[model_name],
                        vertex_offset,
                    )


def main() -> None:
    """Convert the toy STLs into self-colored OBJ files."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    unknown_materials = set(MODEL_MATERIALS.values()) - IMAGE_PALETTE.keys()
    if unknown_materials:
        raise ValueError(f"Missing palette colors for: {sorted(unknown_materials)}")

    models = load_models()
    for model_name, color_name in MODEL_MATERIALS.items():
        export_colored_model(
            models[model_name],
            OUTPUT_DIR / f"{model_name}.obj",
            model_name,
            color_name,
        )

    write_assembled_obj(models)
    print(
        f"Created {len(MODEL_MATERIALS) + 1} self-colored OBJ files in {OUTPUT_DIR}"
    )


if __name__ == "__main__":
    main()
