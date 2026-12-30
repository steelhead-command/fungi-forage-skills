#!/bin/zsh
# Step 4: one screenshot of every tab and Lab bench in test mode (seed 42, frozen clock, sound off), compared with the
# stored baselines. The first run (or a screen with no baseline) stores the baseline and says so.
#   zsh shots.sh            compare
#   zsh shots.sh --rebase   replace every baseline (only when Luke has approved the current look)
# Needs the app installed on the Simulator (the fungi-game-check build). Takes ~1-2 min.
source ${0:A:h}/common.sh
booted || { echo "COULD NOT CHECK: Simulator $UDID is not booted"; exit 2; }
installed || { echo "COULD NOT CHECK: the game is not installed on the Simulator (run fungi-game-check's build first)"; exit 2; }
sim_lock || exit 3; trap 'sim_unlock; xcrun simctl status_bar "$UDID" clear 2>/dev/null' EXIT
xcrun simctl ui "$UDID" appearance light
xcrun simctl status_bar "$UDID" override --time 9:41 --batteryState charged --batteryLevel 100 --cellularBars 4 --wifiBars 3
mkdir -p "$RUN/shots"
# name : launch flags. -shot screens set up their own game state and say when they are ready.
SCREENS=(
  "home:-tab home" "forest:-tab forest" "garden:-shot garden-overview" "guide:-shot guide-list" "market:-shot market"
  "lab-shelf:-shot lab-shelf" "lab-barcode:-shot lab-idle" "lab-breed:-shot lab-breed"
  "map-night:-shot map-night" "map-rain:-shot map-rain" "hunt:-shot hunt-day"   # hunt-*: dropped into the chanterelle slope
)
for s in $SCREENS; do
  name=${s%%:*}; flags=(${=s#*:})
  launch $flags; settle ${${flags[(r)-shot]}:+shot}
  NEW=$RUN/shots/$name.png; shot "$NEW"
  [[ -s $NEW ]] || { echo "COULD NOT CHECK $name: no screenshot"; continue; }
  [[ -n $(app_pid) ]] || echo "CRASH? $name: the game is not running after launch (see logscan)"
  if [[ ${1:-} == --rebase || ! -f $BASE/$name.png ]]; then
    cp "$NEW" "$BASE/$name.png"; echo "BASELINE STORED $name (first run for this screen: nothing to compare)"
  else
    echo "$name: $(python3 -I ${0:A:h}/pixdiff.py "$BASE/$name.png" "$NEW" "$RUN/shots/$name-diff.png" ${DIFF_PCT:-2.0})"
  fi
done
xcrun simctl terminate "$UDID" "$BID" >/dev/null 2>&1
echo "(screens: $RUN/shots; a CHANGED screen is a lead, not a bug: look at the -diff.png and the baseline side by side)"
