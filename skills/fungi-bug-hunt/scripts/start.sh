#!/bin/zsh
# Step 0: open today's hunt folder, mark the start time (for the log and crash scan), say what is available.
#   zsh start.sh          -> prints the hunt folder; export HUNT_RUN=<it> for the other scripts
source ${0:A:h}/common.sh
date '+%Y-%m-%d %H:%M:%S' > "$RUN/.start"
echo "hunt folder: $RUN"
echo "branch: $(git -C "$APP" branch --show-current) @ $(git -C "$APP" rev-parse --short HEAD)"
booted && echo "Simulator: booted" || echo "Simulator: NOT booted (steps 3-6 need it; boot: xcrun simctl boot $UDID)"
installed && echo "game on Simulator: installed" || echo "game on Simulator: NOT installed (fungi-game-check builds it)"
command -v axe >/dev/null && echo "touch tool: axe" || echo "touch tool: none on PATH (check fungi-game-check TOOLS.md for MobileBuildMCP)"
B=($BASE/*.png(N)); (( ${#B} )) && echo "baselines: ${#B} screens" || echo "baselines: none yet (step 4 will store them)"
pgrep -xq xcodebuild && echo "WARNING: an xcodebuild is running now (one heavy job at a time)"
[[ -f $LOCK ]] && echo "NOTE: heavy-job lock held by: $(cat "$LOCK") (steps 3-6 wait up to 15 min for it)"
true
