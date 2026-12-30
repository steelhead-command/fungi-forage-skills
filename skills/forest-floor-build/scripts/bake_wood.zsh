#!/bin/zsh
# bake_wood.zsh <T: tools/floor_pieces of your working copy> <photo dry_branches_medium_01_diff_2k.jpg> <masters folder> <log file> [samples 256] [names ...]
# Bakes twigs, flakes, wood and needles. 1 min 40 s with 256 samples on the MacBook (27 Dec 2026). One bake at a time on a Mac: start it through tools/macjob.zsh of the board.
# ADAPTED from a scratch script of card W1269 (29 Dec 2026): folders are arguments now. NEVER RUN in this form.
set -u
T=${1:?folder tools/floor_pieces}; P=${2:?photo}; OUT=${3:?masters folder}; LOG=${4:?log file}; N=${5:-256}; shift $(( $# < 5 ? $# : 5 ))
[[ -f $T/wood.py && -f $P ]] || { print "wood.py or the photo is not there"; exit 2 }
mkdir -p "$OUT" "${LOG:h}"; export PYTHONDONTWRITEBYTECODE=1 SAMPLES=$N
nice -n 19 /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 --python "$T/wood.py" -- "$P" "$OUT" "$@" > "$LOG" 2>&1; c=$?
grep -E "^(BAKED|BLENDER_DONE|CHECK)|Error|Traceback|^  File|CANCELLED" "$LOG" | tail -30; print "exit $c"; exit $c
