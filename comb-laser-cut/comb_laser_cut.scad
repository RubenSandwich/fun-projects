// Parametric laser-cut comb strip.
// Units: millimeters.

// User parameters
length = 482.95; // [0.1:0.01:1000.0]
height = 72.0; // [0.1:0.1:500.0]
thickness = 5.0; // [0.1:0.1:100.0]
kerf = 0.075; // [0.0:0.001:1.0]
tab_length = 29.0; // [0.1:0.1:200.0]
tab_depth_perc = 50.0; // [0.0:0.1:100.0]
has_end_margins = true;
end_margin = thickness; // [0.0:0.1:100.0]
render_as_2d = true;
generate_range = true;
smallest_length = 300.0; // [0.1:0.01:1000.0]
export_intervals = false;

// Derived geometry
// Kerf is the loss on one side of the cut, so both slot edges add 2 * kerf.
notch_gap = thickness + kerf * 2;
pitch = tab_length + notch_gap;
notch_depth = height * min(max(0, tab_depth_perc), 100) / 100;
// Extend the bottom of each notch by one kerf to compensate for that cut edge.
notch_cut_depth = notch_depth + kerf;
fixed_length = has_end_margins
  ? 2 * end_margin + 2 * tab_length + notch_gap
  : tab_length + notch_gap;

// Internal helpers
/* [Hidden] */
interval_tolerance = 0.000001;
function part_length_for_interval(interval) = fixed_length + interval * pitch;

first_working_interval = max(
  0,
  ceil((smallest_length - fixed_length) / pitch - interval_tolerance)
);
last_working_interval = floor(
  max(0, length - fixed_length) / pitch + interval_tolerance
);
range_spacing = height + thickness * 2;

// Render-time validation
module check_tab_fit() {
  interval_position = max(0, (length - fixed_length) / pitch);
  shortest_interval = max(
    0,
    floor(interval_position + interval_tolerance)
  );
  longest_interval = max(
    0,
    ceil(interval_position - interval_tolerance)
  );
  nearest_interval = round(interval_position);
  nearest_working_length = part_length_for_interval(nearest_interval);
  next_shortest_length = part_length_for_interval(shortest_interval);
  next_longest_length = part_length_for_interval(longest_interval);
  length_fits_tab_pattern = abs(length - nearest_working_length) < interval_tolerance;

  if (!length_fits_tab_pattern) {
    echo(str(
      "\n\ntab_length does not fit the length: ", length,
      ".\nNext shortest working length: ", next_shortest_length,
      ".\nNext longest working length: ", next_longest_length,
      ".\n\n"
    ));
  }
}

// 2D cut profile for one part.
module comb_profile(part_length) {
  pattern_start = has_end_margins ? end_margin + tab_length : 0;
  notch_count = 1 + round(max(0, part_length - fixed_length) / pitch);

  difference() {
    square([part_length, height]);

    if (has_end_margins) {
      translate([0, height - notch_cut_depth])
        square([end_margin, notch_cut_depth + 0.01]);
      translate([part_length - end_margin, height - notch_cut_depth])
        square([end_margin, notch_cut_depth + 0.01]);
    }

    for (notch_index = [0 : notch_count - 1]) {
      translate([pattern_start + notch_index * pitch, height - notch_cut_depth])
        square([notch_gap, notch_cut_depth + 0.01]);
    }
  }
}

// 2D laser profile or 3D preview for one part.
module comb_part(part_length) {
  if (render_as_2d) {
    comb_profile(part_length);
  } else {
    linear_extrude(height = thickness)
      comb_profile(part_length);
  }
}

// Render every working length between smallest_length and length.
module comb_range() {
  if (first_working_interval <= last_working_interval) {
    for (working_interval = [first_working_interval : last_working_interval]) {
      part_length = part_length_for_interval(working_interval);
      echo(str("Rendering comb piece length: ", part_length));
      translate([0, (working_interval - first_working_interval) * range_spacing, 0])
        comb_part(part_length);
    }
  } else {
    echo(str(
      "No working lengths exist between ", smallest_length,
      " and ", length, "."
    ));
  }
}

// Emit machine-readable working lengths for external export scripts.
module emit_working_intervals() {
  echo(str(
    "COMB_PARAM:length=", length,
    ";height=", height,
    ";thickness=", thickness,
    ";kerf=", kerf,
    ";tab_length=", tab_length,
    ";tab_depth_perc=", tab_depth_perc,
    ";has_end_margins=", has_end_margins,
    ";end_margin=", end_margin,
    ";render_as_2d=", render_as_2d,
    ";generate_range=", generate_range,
    ";smallest_length=", smallest_length
  ));

  if (first_working_interval <= last_working_interval) {
    for (working_interval = [first_working_interval : last_working_interval]) {
      echo(str(
        "COMB_INTERVAL:",
        part_length_for_interval(working_interval)
      ));
    }
  }
}

// Render and validate the model.
if (export_intervals) {
  emit_working_intervals();
} else {
  check_tab_fit();
  if (generate_range) {
    comb_range();
  } else {
    comb_part(length);
  }
}

