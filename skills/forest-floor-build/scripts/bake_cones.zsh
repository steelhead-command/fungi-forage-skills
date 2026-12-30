#!/bin/zsh
# bake_cones.zsh <working copy W> <scratch folder that holds parts/ from cones_parts.py> <samples> <cone> [<cone> ...]
# Bakes one cone after the other into <scratch>/raw. 1:50 to 2:45 minutes each with 256 samples (27 Dec 2026). Start it through tools/macjob.zsh of the board.
# The code is copied into the scratch folder first: a program that opens files under Desktop makes macOS ask, and everything stands still.
# ADAPTED from a scratch script of card W1269 (29 Dec 2026): folders are arguments now. NEVER RUN in this form.
set -eu
W=${1:?working copy}; S=${2:?scratch}; N=${3:?samples}; shift 3; (( $# )) || { print "which cones?"; exit 2 }
[[ -d $S/parts ]] || { print "no parts/ in $S: run cones_parts.py first"; exit 2 }
mkdir -p "$S/run/tools/floor_pieces" "$S/run/Art/floor_pieces" "$S/raw"; cp "$W"/tools/floor_pieces/cones*.py "$S/run/tools/floor_pieces/"; cp "$W/Art/floor_pieces/cones_layout.json" "$S/run/Art/floor_pieces/"
for c in "$@"; do
  nice -n 19 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P "$S/run/tools/floor_pieces/cones_bake.py" -- $c "$S/parts" "$S/raw" $N > "$S/raw/$c.log" 2>&1 || { tail -5 "$S/raw/$c.log"; exit 1 }
  print "$c done"
done
