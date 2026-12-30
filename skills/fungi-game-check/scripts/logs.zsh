#!/bin/zsh
# logs: the game's recent Simulator log and any crash reports, summarised (no lock needed: it only reads).
#   zsh logs.zsh [minutes]      default 5
# Full log: night-run/check-logs/<stamp>-sim-log.txt. Prints error/fault counts, the first 5 of them, and new crash reports.
source ${0:A:h}/common.zsh
MIN=${1:-5}; OUT=$LOGDIR/$STAMP-sim-log.txt
xcrun simctl spawn $SIM_UDID log show --last ${MIN}m --style compact --predicate 'process == "MushroomGame"' > "$OUT" 2>/dev/null \
  || { echo "FAIL  could not read the Simulator log (is it booted?)"; exit 1; }
echo "log: $(grep -c . "$OUT") lines in the last $MIN min, $(grep -cE '^\S+ \S+ E ' "$OUT") errors, $(grep -cE '^\S+ \S+ F ' "$OUT") faults - $OUT"
grep -m5 -E '^\S+ \S+ (E|F) ' "$OUT" | cut -c1-240 | sed 's/^/      /'
CR=$(find ~/Library/Logs/DiagnosticReports -name 'MushroomGame*' -mmin -$MIN 2>/dev/null)
if [[ -n $CR ]]; then echo "CRASH reports (last $MIN min):"; echo "$CR" | sed 's/^/      /'
  for f in ${(f)CR}; do grep -m3 -E '"exception"|"type"|"signal"|termination' "$f" | cut -c1-200 | sed 's/^/        /'; done
else echo "no crash reports in the last $MIN min"; fi
