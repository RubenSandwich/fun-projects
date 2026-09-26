import argparse
from pathlib import Path

from escpos.printer import Usb

# python3 print_image.py path/to/image.png

parser = argparse.ArgumentParser(description="Print a PNG image.")
parser.add_argument("image", type=Path, help="Path to the PNG image to print")
args = parser.parse_args()

if not args.image.is_file():
    parser.error(f"image file not found: {args.image}")

if args.image.suffix.lower() != ".png":
    parser.error("image must be a PNG file")

printer = Usb(
    0x4B43,
    0x3538,
    0,
    profile="ZJ-5870",
    in_ep=81,
    out_ep=3,
)
printer.image(str(args.image))
printer.ln(3)
