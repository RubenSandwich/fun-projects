# Stacking Tower Toy

This is the standalone project for a 3D-printable stacking tower toy. It
contains the model generator, STL parts and dowels, and recolor references.
All model dimensions are in millimeters.

![Recolored stacking tower toy with birch dowels](recolor/recolored_toy.png)

## Project layout

- `generate_models.py` generates the toy parts, three dowel segments,
  and a part-only assembled reference in `models/`.
- `generate_sphere_halves.py` creates a split, pin-aligned sphere variant in
  `models/split_sphere/` without replacing the original sphere STL.
- `convert_stls_to_obj.py` converts those STLs to self-colored OBJ
  files in `models/colored_objs/`.
- `models/` contains the generated STL files. Dowels remain
  separate from the blue base; no ZIP archive is generated.
- `recolor/` contains the source toy image, recolor script, and preview.
- `stacking_tower_toy_reference.png` is the original toy reference photo.
- `tests/` contains hash checks for printable parts and dowels, plus an
  OrcaSlicer no-support test.

Set `INCLUDE_DOWELS_IN_ASSEMBLY = True` in `generate_models.py` to
also place the dowels as separate meshes in the assembled reference. The
default is `False`; standalone dowel STLs are generated either way.

## Requirements

- Install [uv](https://docs.astral.sh/uv/) and use Python 3.13, selected by
  `.python-version`.
- `build123d==0.13.0` is installed with `uv sync`.
- The build123d converter embeds vertex colors in each OBJ using the XYZRGB
  extension, so no MTL file is needed. This extension is not supported by every
  OBJ reader; some may display the geometry without its colors.
- The test suite uses pytest, installed with `uv sync --group test`.
- OrcaSlicer 2.5.1 CLI is required for the optional slicer test. If it is not
  installed in a standard location or on `PATH`, set `ORCASLICER_CLI` to its
  executable and, if needed, `ORCASLICER_DATADIR` to its profile directory.

## Generating and exporting models

Run these commands from this directory:

```sh
# Install the modeling dependency
uv sync

# Generate STL models with build123d
uv run --locked python generate_models.py

# Generate the alternate sphere halves and alignment pins
uv run --locked python generate_sphere_halves.py

# Convert the STLs to self-colored OBJ files
uv run --locked python convert_stls_to_obj.py
```

The split-sphere script keeps the original sphere's 60 × 60 × 57 mm envelope.
It exports two 28.5 mm-tall halves with their flat faces oriented down for
printing, plus a 3 × 10 mm alignment pin; print three pins. Each half has three
3.4 mm diameter, 5 mm deep pin holes. Glue the pins into one half, then mate
the other half with its flat face against it. The original
`models/04_blue_sphere.stl` is unchanged.

Create the environment and install the locked test dependencies:

```sh
uv sync --group test
```

Run the test suite:

```sh
uv run --locked --group test pytest
```

An autouse session fixture in `tests/conftest.py` runs `generate_models.py`
before the tests execute, whether pytest is started here or from the repository
root. Printable-part and dowel hashes are checked against freshly generated
models. The assembled reference is intentionally excluded from hash checks.
The generator writes the toy parts, dowels, and
`stacking_tower_toy_assembled.stl` to `models/`; it does not create a ZIP
archive. Update expected hashes only after an intentional geometry change.

## 3D-print settings and validation

The support-free OrcaSlicer 2.5.1 check used:

- PETG, using a generic profile at 255 °C nozzle and 80 °C bed (follow the
  temperature range recommended by your own filament manufacturer).
- 0.6 mm nozzle.
- 0.18 mm layer height and first-layer height.
- Supports disabled.

All 12 individual stacking tower toy part and dowel STLs passed OrcaSlicer's
strict support check in their generated orientation. The assembled toy
reference STL did not: OrcaSlicer reported a floating cantilever with supports
disabled. Treat it as an assembly preview; print the toy pieces and dowels
separately.

`tests/test_slicer.py` repeats the strict support check for every individual
toy part and dowel and deliberately skips `stacking_tower_toy_assembled.stl`.

No printer model was specified, so the check used a 200 × 200 mm bed and a
temporary 400 mm Z limit to isolate support behavior. Check your printer's
actual build volume: the lower dowel is 116.5 mm long, and the assembled
reference is 340 mm tall. The strict check validates slicer support analysis,
not bed adhesion or PETG surface quality; a brim may help stabilize the tall,
narrow dowels without adding supports.

FFmpeg and FFprobe are needed only to recreate the recolor preview:

```sh
uv run --locked python recolor/recolor_toy.py \
  recolor/toy_original.png \
  recolor/recolored_toy.png
```

## Dowel models

The stacking tower toy generator creates three separate **6 mm diameter**
dowel STLs. Both ends of each have a 1.2 mm chamfer. The assembled toy
reference excludes dowels by default; set `INCLUDE_DOWELS_IN_ASSEMBLY = True`
to include them as separate meshes. Lengths place dowel joints inside toy
pieces:

| Section, bottom to top | Approximate length | End/joint position |
|---|---:|---|
| Lower | 116.5 mm | Ends halfway through the orange piece (fourth from the bottom) |
| Middle | 84 mm | Runs from the orange-piece midpoint to the blue-sphere midpoint |
| Upper | 84 mm | Runs from the sphere midpoint to halfway through the white piece |

The estimated dowel span is 284.5 mm. The top-red and white toy pieces remain
separate STLs, but are glued together during assembly. The upper dowel ends
halfway through the white portion of that glued top assembly, leaving 55.5 mm
of the top assembly above its end. These estimates use the modeled toy-piece
heights; dry-stack and verify the fit before assembly.

The STL dowels are for optional printing. For wooden dowels, use smooth,
straight 6 mm birch stock; 400 mm is enough for all three sections.

## Assembly of the stacking tower toy

![Stacking tower toy assembly appearance](recolor/recolored_toy.png)

The toy-piece order from bottom to top is blue base, green, purple, orange,
yellow, blue sphere, red cylinder, white/natural-wood piece, and top-red piece.
The generator keeps the white and top-red pieces as separate toy models; glue
them together with their holes aligned before stacking. The bottom dowel is
glued into the blue base during assembly, not fused to it during generation.

### Using wooden dowels

1. Cut three smooth 6 mm birch dowels to approximately 116.5 mm, 84 mm, and
   84 mm with a fine-tooth saw.
2. Sand the cut ends until they have a small chamfer, then apply wood oil to
   finish the dowels. Keep the lower dowel's 24 mm base-insertion area
   un-oiled, or oil it only after the glue has cured.
3. Glue the lower dowel into the blue base, keeping it centered and straight;
   allow the adhesive to cure.
4. Stack the other toy pieces in order. Seat the middle dowel against the
   lower dowel halfway through the orange piece, and seat the upper dowel
   against the middle dowel halfway through the blue sphere. The upper dowel
   ends halfway through the white piece.

### Using 3D-printed dowels

1. Print `dowel_lower.stl`, `dowel_middle.stl`, and `dowel_upper.stl` from
   `models/`. Their end chamfers are included in the models, and the assembled
   reference STL shows them positioned in the tower as separate meshes.
2. Remove strings or brims without sanding away the chamfers, then test-fit
   each dowel through the 6.2 mm straight bores.
3. Glue the lower dowel into the blue base, keeping it centered and straight;
   allow the adhesive to cure.
4. Stack the remaining pieces in order, seating the dowel joints halfway
   through the orange piece and blue sphere, and the upper dowel end halfway
   through the white piece.

Plain butt joints align inside the pieces but do not lock together. Add a
connector or glue the dowel joints if the tower must be lifted as one unit.
The dowels are separate from the tower-piece STL models.
