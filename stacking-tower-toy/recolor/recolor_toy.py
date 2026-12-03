from __future__ import annotations

import argparse
import colorsys
import subprocess
from collections.abc import Iterator
from pathlib import Path

RGB = tuple[int, int, int]
REFERENCE_IMAGE_SIZE = (1088, 768)

PALETTE: dict[str, RGB] = {
    "base": (114, 171, 220),
    "green": (186, 234, 188),
    "purple": (217, 195, 244),
    "orange": (239, 199, 131),
    "yellow": (244, 228, 146),
    "sphere": (168, 209, 224),
    "red_piece": (213, 100, 99),
    "cream": (243, 229, 220),
    "birch": (218, 195, 154),
}

CREAM_REGION = (837, 169, 881, 241)
DOWEL_REGIONS = (
    (94, 230, 111, 349),
    (157, 204, 173, 305),
    (239, 204, 254, 228),
    (402, 121, 420, 211),
    (485, 145, 501, 191),
    (568, 112, 584, 205),
    (650, 112, 668, 207),
    (746, 149, 764, 194),
)


def scale_region(
    region: tuple[int, int, int, int],
    scale_x: float,
    scale_y: float,
) -> tuple[int, int, int, int]:
    """Scale a reference-image rectangle to the current image dimensions."""
    left, top, right, bottom = region
    return (
        round(left * scale_x),
        round(top * scale_y),
        round(right * scale_x),
        round(bottom * scale_y),
    )


def get_dimensions(source: Path) -> tuple[int, int]:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height",
            "-of",
            "csv=s=x:p=0",
            str(source),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    width, height = result.stdout.strip().split("x")
    return int(width), int(height)


def connected_components(
    mask: bytearray, width: int, height: int
) -> Iterator[tuple[list[int], int, int, int, int]]:
    """Yield 8-connected masked pixels and each component's bounding box."""
    seen = bytearray(len(mask))
    for start, is_masked in enumerate(mask):
        if not is_masked or seen[start]:
            continue

        seen[start] = 1
        stack = [start]
        indices = []
        min_x = max_x = start % width
        min_y = max_y = start // width

        while stack:
            index = stack.pop()
            indices.append(index)
            x = index % width
            y = index // width
            min_x = min(min_x, x)
            max_x = max(max_x, x)
            min_y = min(min_y, y)
            max_y = max(max_y, y)

            for neighbor_x, neighbor_y in (
                (x - 1, y - 1),
                (x, y - 1),
                (x + 1, y - 1),
                (x - 1, y),
                (x + 1, y),
                (x - 1, y + 1),
                (x, y + 1),
                (x + 1, y + 1),
            ):
                if not (0 <= neighbor_x < width and 0 <= neighbor_y < height):
                    continue
                neighbor = neighbor_y * width + neighbor_x
                if mask[neighbor] and not seen[neighbor]:
                    seen[neighbor] = 1
                    stack.append(neighbor)

        yield indices, min_x, min_y, max_x, max_y


def recolor(
    source_saturation: int,
    source_value: int,
    target: RGB,
    reference_saturation: float,
    value_scale: float = 1,
) -> RGB:
    target_hue, target_saturation, target_value = colorsys.rgb_to_hsv(
        *(channel / 255 for channel in target)
    )
    saturation = min(
        target_saturation,
        target_saturation * (source_saturation / 255) / reference_saturation,
    )
    value = min(
        1,
        target_value * (0.45 + 0.55 * source_value / 255) * value_scale,
    )
    red, green, blue = colorsys.hsv_to_rgb(target_hue, saturation, value)
    return round(red * 255), round(green * 255), round(blue * 255)


def process_image(source: Path, destination: Path) -> None:
    width, height = get_dimensions(source)
    raw = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(source),
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ],
        check=True,
        capture_output=True,
    ).stdout
    if len(raw) != width * height * 3:
        raise ValueError("Decoded image dimensions did not match the pixel data")

    pixel_count = width * height
    scale_x = width / REFERENCE_IMAGE_SIZE[0]
    scale_y = height / REFERENCE_IMAGE_SIZE[1]
    cream_left, cream_top, cream_right, cream_bottom = scale_region(
        CREAM_REGION, scale_x, scale_y
    )
    hues = bytearray(pixel_count)
    saturations = bytearray(pixel_count)
    values = bytearray(pixel_count)
    blue_mask = bytearray(pixel_count)
    birch_mask = bytearray(pixel_count)
    cream_mask = bytearray(pixel_count)

    for index in range(pixel_count):
        offset = index * 3
        hue, saturation, value = colorsys.rgb_to_hsv(
            raw[offset] / 255, raw[offset + 1] / 255, raw[offset + 2] / 255
        )
        hues[index] = round(hue * 255)
        saturations[index] = round(saturation * 255)
        values[index] = round(value * 255)
        blue_mask[index] = (
            1 if 137 <= hues[index] <= 174 and saturations[index] >= 30 else 0
        )
        birch_mask[index] = (
            1
            if 11 <= hues[index] <= 46
            and 12 <= saturations[index] <= 190
            and values[index] >= 135
            else 0
        )
        x = index % width
        y = index // width
        cream_mask[index] = (
            1
            if cream_left <= x < cream_right
            and cream_top <= y < cream_bottom
            and 8 <= hues[index] <= 50
            and 1 <= saturations[index] <= 80
            and values[index] >= 140
            else 0
        )

    blue_kinds = bytearray(pixel_count)
    for index in range(pixel_count):
        if blue_mask[index]:
            blue_kinds[index] = 1 if values[index] < 112 else 2

    for indices, min_x, min_y, max_x, max_y in connected_components(
        blue_mask, width, height
    ):
        if len(indices) < 80:
            continue
        component_width = max_x - min_x + 1
        component_height = max_y - min_y + 1
        kind = 1 if component_width / component_height > 1.45 else 2
        for index in indices:
            blue_kinds[index] = kind

    for region in DOWEL_REGIONS:
        left, top, right, bottom = scale_region(region, scale_x, scale_y)
        for y in range(top, bottom):
            for x in range(left, right):
                index = y * width + x
                if birch_mask[index]:
                    birch_mask[index] = 2
                else:
                    birch_mask[index] = 0

    output = bytearray(raw)
    recolored_counts = {name: 0 for name in PALETTE}
    for index in range(pixel_count):
        hue = hues[index]
        saturation = saturations[index]
        value = values[index]
        if saturation < 18:
            continue

        target_name = None
        if birch_mask[index] == 2:
            target_name = "birch"
        elif cream_mask[index]:
            target_name = "cream"
        elif blue_kinds[index] == 1:
            target_name = "base"
        elif blue_kinds[index] == 2:
            target_name = "sphere"
        elif 63 <= hue <= 110:
            target_name = "green"
        elif 177 <= hue <= 226:
            target_name = "purple"
        elif 6 <= hue <= 25:
            target_name = "orange"
        elif 27 <= hue <= 54:
            target_name = "yellow"
        elif hue >= 243 or hue <= 4:
            target_name = "red_piece"

        if target_name is None:
            continue

        target = PALETTE[target_name]
        if target_name == "birch":
            new_pixel = recolor(
                saturation,
                value,
                target,
                reference_saturation=0.30,
            )
        else:
            reference = {
                "base": 0.45,
                "green": 0.70,
                "purple": 0.55,
                "orange": 0.90,
                "yellow": 0.90,
                "sphere": 0.78,
                "red_piece": 0.82,
                "cream": 0.16,
            }[target_name]
            new_pixel = recolor(
                saturation,
                value,
                target,
                reference_saturation=reference,
            )
        output[index * 3 : index * 3 + 3] = bytes(new_pixel)
        recolored_counts[target_name] += 1

    destination.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s:v",
            f"{width}x{height}",
            "-i",
            "-",
            "-frames:v",
            "1",
            "-compression_level",
            "9",
            str(destination),
        ],
        input=output,
        check=True,
    )
    for name, count in recolored_counts.items():
        print(f"{name}: {count:,} pixels")
    print(f"Saved {destination} ({width}x{height})")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    process_image(args.source, args.destination)


if __name__ == "__main__":
    main()
