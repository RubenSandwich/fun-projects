## Comb Laser Cut

Parametric OpenSCAD model for laser-cut comb strips. The model can render one comb length or a range of working lengths that fit the tab pattern.

Units are millimeters. Adjust the parameters at the top of `comb_laser_cut.scad` to match the material, kerf, and desired comb dimensions.

![Laser-cut comb strips laid out](./pictures/IMG_0283.jpeg)

![Assembled comb-strip organizer](./pictures/IMG_0286.jpeg)

### Export SVG Pieces

With OpenSCAD installed, run:

```sh
./export_comb_pieces.sh
```

The script exports one SVG for each working length and a `parameters.json` file into a timestamped `pieces_*` folder. An alternate SCAD file and output folder can be supplied as arguments:

```sh
./export_comb_pieces.sh path/to/model.scad path/to/output_folder
```

MIT License
