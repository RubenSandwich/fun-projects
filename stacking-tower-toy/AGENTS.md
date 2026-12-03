# Stacking Tower Toy Project Notes

- Keep changes for this standalone stacking tower toy project inside this
  folder.
- `generate_models.py` writes the nine individual part STLs, three
  dowel STLs, and assembled reference into `models/`. Do not add a
  ZIP-generation step.
- `generate_sphere_halves.py` writes an optional split-sphere print set to
  `models/split_sphere/` and leaves the primary sphere STL unchanged.
- An autouse session fixture in `tests/conftest.py` regenerates the models
  before tests execute, including when pytest is started from the repository
  root.
- Model dimensions and STL coordinates are in millimeters; the assembled
  stacking tower toy is 340 mm tall.
- The estimated support uses three 6 mm dowel sections (about 116.5, 84, and
  84 mm) with 1.2 mm end chamfers. Place them in the assembled reference at
  z=0, 116.5, and 200.5 mm. Keep them separate meshes; the lower dowel is
  glued into the base only during physical assembly.
- The assembled reference excludes dowels by default. Set
  `INCLUDE_DOWELS_IN_ASSEMBLY = True` to include them as separate meshes.
  The white and top-red part geometries remain separate and are glued together
  during physical assembly.
- Use uv for environment setup and tests: run `uv sync --group test`, then
  `uv run --locked --group test pytest`. Run
  `uv run --locked python generate_models.py` to regenerate models.
- Keep `pyproject.toml`, `.python-version`, and `uv.lock` aligned. Model
  generation and OBJ conversion use build123d; FFmpeg/FFprobe are only needed
  to recreate the recolor preview.
- After model changes, run the pytest suite. Update baseline hashes only for
  intentional geometry changes. `tests/test_model_hashes.py` intentionally
  excludes the assembled reference STL.
- The slicer test checks every printable component with OrcaSlicer; the
  assembled reference is intentionally excluded.
- Keep original and recolored reference images, and their script, in `recolor/`.
