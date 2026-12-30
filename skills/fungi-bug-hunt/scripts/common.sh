#!/bin/zsh
# Shared paths and helpers for fungi-bug-hunt. Sourced, never run. Read-only on the repo: the hunt writes only under
# night-run/hunt/ (beside app/, outside git).
APP=${0:A:h:h:h:h:h}                       # .../Mushroom-Game/app
GAME=${APP:h}                               # .../Mushroom-Game
HUNT=$GAME/night-run/hunt
BASE=$HUNT/baselines
UDID=${HUNT_UDID:-YOUR-SIMULATOR-ID}   # Simulator "iPhone 16"
BID=com.thundergrouse.mushroomgame
RUN=${HUNT_RUN:-$HUNT/$(date +%Y-%m-%d)}    # this hunt's folder; set HUNT_RUN to share one across scripts
mkdir -p "$RUN" "$BASE"

# One heavy job at a time (xcodebuild, Simulator session, Blender). Same lock file and format as fungi-game-check
# (night-run/.heavy-job.lock, one line "<pid> <job> <start>"; a dead pid is stale). Busy: wait up to 15 min, then exit 3.
LOCK=$GAME/night-run/.heavy-job.lock
sim_lock() {
  local waited=0 pid other
  while true; do
    if [[ -f $LOCK ]]; then
      pid=$(cut -d' ' -f1 "$LOCK" 2>/dev/null)
      if [[ -n $pid ]] && kill -0 $pid 2>/dev/null; then
        (( waited >= 900 )) && { echo "BUSY: another heavy job holds the lock 15+ min: $(cat "$LOCK"); skipped"; return 3; }
        sleep 15; (( waited += 15 )); continue
      fi
      rm -f "$LOCK"
    fi
    other=$( { pgrep -lx xcodebuild; pgrep -lf '[Bb]lender.*( -b |--background)'; } | head -1)
    if [[ -n $other ]]; then
      (( waited >= 900 )) && { echo "BUSY: a heavy job runs without the lock 15+ min: $other; skipped"; return 3; }
      sleep 15; (( waited += 15 )); continue
    fi
    ( set -o noclobber; echo "$$ fungi-bug-hunt-${ZSH_ARGZERO:t:r} $(date '+%F %T')" > "$LOCK" ) 2>/dev/null && return 0
  done
}
# Callers, at top level (a trap set inside a zsh function fires when the function returns):
#   sim_lock || exit 3; trap sim_unlock EXIT
sim_unlock() { [[ -f $LOCK && $(cut -d' ' -f1 "$LOCK") == $$ ]] && rm -f "$LOCK"; }

booted() { xcrun simctl list devices booted | grep -q "$UDID"; }
installed() { xcrun simctl get_app_container "$UDID" "$BID" app >/dev/null 2>&1; }
data_dir() { xcrun simctl get_app_container "$UDID" "$BID" data 2>/dev/null; }
app_pid() { pgrep -f "MushroomGame.app/MushroomGame" | head -1; }

# Always test mode, always silent. Extra flags pass through (e.g. -tab lab, -shot lab-idle).
launch() {
  xcrun simctl terminate "$UDID" "$BID" >/dev/null 2>&1
  local d=$(data_dir); [[ -n $d ]] && rm -f "$d/Documents/shot-ready.txt"   # never read the last screen's "ready"
  xcrun simctl launch "$UDID" "$BID" -testMode -soundOff -silent "$@" >/dev/null
}

# Wait for a -shot screen to say it is ready (Documents/shot-ready.txt), else for a fixed settle time.
settle() {
  local d=$(data_dir) i=0
  if [[ -n ${1:-} && -n $d ]]; then
    while (( i < 30 )); do [[ -f $d/Documents/shot-ready.txt ]] && { sleep 1; return 0; }; sleep 1; (( i++ )); done
  fi
  sleep ${SETTLE:-5}
}

shot() { xcrun simctl io "$UDID" screenshot --type=png "$1" >/dev/null 2>&1; }
state() { cat "$(data_dir)/Library/Application Support/test-state.json" 2>/dev/null; }

# Long output is summarised before anyone reads it: problem lines first, then the tail. Full log stays on disk.
summ() {
  local log=$1
  grep -E '^FAIL|FAIL |error:|fatal|Fatal|crash|Crash|BUSY|STALL|failed' "$log" | grep -v 'warning:' | cut -c1-240 | head -25
  echo "… last lines:"; grep -v 'warning:' "$log" | tail -4 | cut -c1-240
  echo "(full log: $log)"
}
