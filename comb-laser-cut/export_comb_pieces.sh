#!/bin/bash
# Export every valid part length between smallest_length and length.
# Usage: ./export_comb_pieces.sh [path/to/comb_laser_cut.scad] [output_folder]

set -euo pipefail

if [[ -t 0 && -t 1 ]]; then
  trap 'read -r -p "Press Enter to close this window..."' EXIT
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCAD="${1:-$SCRIPT_DIR/comb_laser_cut.scad}"
if [[ "$SCAD" != /* ]]; then
  SCAD="$PWD/$SCAD"
fi
SCAD="$(cd "$(dirname "$SCAD")" && pwd)/$(basename "$SCAD")"
timestamp="$(date +%Y%m%d_%l%M%p | tr -d ' ')"
OUTDIR="${2:-$SCRIPT_DIR/pieces_$timestamp}"
if [[ "$OUTDIR" != /* ]]; then
  OUTDIR="$PWD/$OUTDIR"
fi

if [[ ! -f "$SCAD" ]]; then
  echo "SCAD file not found: $SCAD" >&2
  exit 1
fi

if [[ -x "/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD" ]]; then
  OPENSCAD="/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD"
elif command -v openscad >/dev/null 2>&1; then
  OPENSCAD="$(command -v openscad)"
else
  echo "OpenSCAD executable not found." >&2
  exit 1
fi

mkdir -p "$OUTDIR"

interval_log="$OUTDIR/.intervals.log"
interval_probe="$OUTDIR/.intervals.csg"
if ! "$OPENSCAD" \
  -D "export_intervals=true" \
  -o "$interval_probe" \
  "$SCAD" >"$interval_log" 2>&1; then
  cat "$interval_log" >&2
  rm -f "$interval_log" "$interval_probe"
  exit 1
fi

interval_lengths=()
while IFS= read -r part_length; do
  if [[ -n "$part_length" ]]; then
    interval_lengths+=("$part_length")
  fi
done < <(sed -nE 's/.*COMB_INTERVAL:([0-9]+([.][0-9]+)?).*/\1/p' "$interval_log")

parameter_record="$(sed -nE 's/.*COMB_PARAM:([^\"]*).*/\1/p' "$interval_log" | head -n 1)"
if [[ -z "$parameter_record" ]]; then
  echo "No parameter record was emitted by $SCAD." >&2
  rm -f "$interval_log" "$interval_probe"
  exit 1
fi

awk -F'[=;]' '{
  for (i = 1; i < NF; i += 2) values[$i] = $(i + 1);
}
END {
  print "{";
  printf "  \"length\": %s,\n", values["length"];
  printf "  \"height\": %s,\n", values["height"];
  printf "  \"thickness\": %s,\n", values["thickness"];
  printf "  \"kerf\": %s,\n", values["kerf"];
  printf "  \"tab_length\": %s,\n", values["tab_length"];
  printf "  \"tab_depth_perc\": %s,\n", values["tab_depth_perc"];
  printf "  \"has_end_margins\": %s,\n", values["has_end_margins"];
  printf "  \"end_margin\": %s,\n", values["end_margin"];
  printf "  \"render_as_2d\": %s,\n", values["render_as_2d"];
  printf "  \"generate_range\": %s,\n", values["generate_range"];
  printf "  \"smallest_length\": %s\n", values["smallest_length"];
  print "}";
}' <<< "$parameter_record" > "$OUTDIR/parameters.json"
rm -f "$interval_log" "$interval_probe"

if (( ${#interval_lengths[@]} == 0 )); then
  echo "No working intervals were emitted by $SCAD."
  exit 0
fi

echo "Exporting ${#interval_lengths[@]} SCAD-emitted intervals to $OUTDIR"
for part_length in "${interval_lengths[@]}"; do
  length_label="$(awk -v value="$part_length" 'BEGIN {
    label = sprintf("%.6f", value);
    sub(/0+$/, "", label);
    sub(/[.]$/, "", label);
    print label;
  }')"
  output="$OUTDIR/piece_${length_label}.svg"

  "$OPENSCAD" \
    -D "generate_range=false" \
    -D "length=$part_length" \
    -o "$output" \
    "$SCAD"
  echo "Created $output"
done
