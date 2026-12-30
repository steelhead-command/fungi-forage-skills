#!/bin/zsh
# Fallback Simulator BUILD of a fix worktree (no install, no launch), for when the fungi-game-check skill is missing.
# One heavy job at a time: waits up to 15 min for any other xcodebuild or Blender to finish, then gives up (exit 3)
# instead of running alongside it.
#   zsh sim-build.sh <worktree>
WT=${1:A}
[[ -f $WT/project.yml ]] || { echo "Usage: zsh sim-build.sh <fix worktree>"; exit 2; }
DD=${WT:h:h}/dd/${WT:t}
LOG=${WT:h:h}/fix-logs/${WT:t}/sim-build.log
mkdir -p "${LOG:h}"
waited=0
while pgrep -xq xcodebuild || pgrep -iq blender; do
  (( waited >= 900 )) && { echo "BUSY: another xcodebuild or Blender job has run for 15+ min; not building alongside it"; exit 3; }
  (( waited % 60 == 0 )) && echo "waiting for the other heavy job ($waited s)"
  sleep 10; (( waited += 10 ))
done
cd "$WT" && xcodegen generate -q || { echo "XCODEGEN FAILED"; exit 1; }
if xcodebuild build -project MushroomGame.xcodeproj -scheme MushroomGame \
     -destination 'platform=iOS Simulator,id=YOUR-SIMULATOR-ID' \
     -derivedDataPath "$DD" -quiet > "$LOG" 2>&1; then
  echo "SIM BUILD OK  ($DD/Build/Products/Debug-iphonesimulator/MushroomGame.app)"
else
  echo "SIM BUILD FAILED  ($LOG)"; grep -E "error:" "$LOG" | head -10; exit 1
fi
