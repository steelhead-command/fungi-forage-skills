#!/bin/zsh
# Step 5: the game's errors, faults and crashes since the hunt started (start.sh writes $RUN/.start).
#   zsh logscan.sh
# Prints counts of each distinct error line (top 15, timestamps stripped) and any new crash report, summarised.
source ${0:A:h}/common.sh
[[ -f $RUN/.start ]] || { echo "no $RUN/.start: run start.sh at the beginning of the hunt"; exit 2; }
SINCE=$(cat "$RUN/.start")
LOG=$RUN/console.log
xcrun simctl spawn "$UDID" log show --start "$SINCE" --style compact \
  --predicate 'process == "MushroomGame" AND (messageType == error OR messageType == fault OR eventMessage CONTAINS[c] "fatal" OR eventMessage CONTAINS[c] "crash" OR eventMessage CONTAINS[c] "hang")' \
  > "$LOG" 2>&1
# Apple's own redacted system chatter, seen on a clean launch (29 Oct 2026): not the game's bugs
NOISE='<compose failure \[shared UUID\]>|getpwuid_r did not find a match|com\.apple\.dt\.(xctest|automationmode)|query runtime issue reporting'   # last three: the touch-test runner itself
echo "console: $(grep -vc '^Timestamp' "$LOG") error/fault lines since $SINCE, $(grep -Ec "$NOISE" "$LOG") of them known system noise (full: $LOG)"
# strip the timestamp/pid columns so repeats group together
sed -E 's/^[0-9-]+ [0-9:.]+ +[A-Za-z]+ +[A-Za-z]+\[[0-9:a-f]+\] *//' "$LOG" | grep -v '^Timestamp' | grep -Ev "$NOISE" | cut -c1-200 | sort | uniq -c | sort -rn | head -15
echo "crash reports:"
CR=(${(f)"$(find ~/Library/Logs/DiagnosticReports -name 'MushroomGame*' -newer "$RUN/.start" 2>/dev/null)"})
(( ${#CR} )) || echo "  none new"
for f in $CR; do
  echo "  $f"
  # .ips: line 1 is a JSON header, the rest JSON; pull the exception and the first frames of the crashed thread
  python3 -I - "$f" <<'EOF'
import json, sys
t = open(sys.argv[1]).read().split("\n", 1)
try:
    b = json.loads(t[1]); ex = b.get("exception", {}); term = b.get("termination", {})
    print("   ", ex.get("type"), ex.get("signal"), "|", term.get("indicator", ""), "|", (b.get("asi") or {}))
    th = next((x for x in b.get("threads", []) if x.get("triggered")), {})
    imgs = b.get("usedImages", [])
    for fr in th.get("frames", [])[:8]:
        print("     ", imgs[fr["imageIndex"]].get("name", "?") if fr.get("imageIndex", -1) < len(imgs) else "?", fr.get("symbol", hex(fr.get("imageOffset", 0))))
except Exception as e:
    print("    (could not parse:", e, ") first lines:"); print(t[0][:300])
EOF
done
