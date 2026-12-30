# Shared paths and the one-heavy-job lock. Sourced by quick.zsh, sim.zsh, phone.zsh and lock.zsh.
SKILL=${${(%):-%x}:A:h:h}
GAME=${SKILL:h:h:h:h}                    # .../Mushroom-Game
APP=${FGC_APP:-$GAME/app}                # the copy to test; FGC_APP=<worktree> tests a worktree
APPTAG=${${FGC_APP:+-${FGC_APP:t}}:-}    # per-copy suffix so worktrees do not share a build folder
NR=$GAME/night-run
SIM_UDID=${FGC_SIM:-YOUR-SIMULATOR-ID}   # iPhone 16
BUNDLE=com.thundergrouse.mushroomgame
LOCK=${FGC_LOCK:-$NR/.heavy-job.lock}    # one line: <pid> <job> <start time>
LOGDIR=$NR/check-logs; mkdir -p "$LOGDIR"
STAMP=$(date +%Y-%m-%d-%H%M%S)

# take_lock <job>: one heavy job (xcodebuild, Simulator, swift build, Blender) at a time on this Mac.
# A lock whose PID is dead is stale and cleared. Busy: wait up to FGC_WAIT minutes (default 0), then exit 75.
take_lock() {
  local job=$1 waited=0 pid
  while true; do
    if [[ -f $LOCK ]]; then
      pid=$(cut -d' ' -f1 "$LOCK" 2>/dev/null)
      if [[ -n $pid ]] && kill -0 $pid 2>/dev/null; then
        if (( waited >= ${FGC_WAIT:-0} * 60 )); then echo "BUSY  another heavy job holds the lock: $(cat "$LOCK")"; exit 75; fi
        sleep 15; (( waited += 15 )); continue
      fi
      echo "note  cleared a stale lock: $(cat "$LOCK")"; rm -f "$LOCK"
    fi
    # A heavy job started outside this skill (no lock) still counts. A hung `xcodebuild -runFirstLaunch`
    # (waiting on an admin password after an Xcode update, 6 Nov) is not a heavy job and does not block.
    # FGC_LOCK set to a second lane (e.g. the Xcode lane, 7 Nov) ignores Blender renders: they hold the main lock.
    local other=$( { pgrep -lf '(^|/)xcodebuild( |$)' | grep -v -- '-runFirstLaunch'; [[ -z ${FGC_LOCK:-} ]] && pgrep -lf '^[^ ]*[Bb]lender.*( -b |--background)'; } | head -1)
    if [[ -n $other ]]; then
      if (( waited >= ${FGC_WAIT:-0} * 60 )); then echo "BUSY  a heavy job is running without the lock: $other"; exit 75; fi
      sleep 15; (( waited += 15 )); continue
    fi
    ( set -o noclobber; echo "$$ $job $(date '+%F %T')" > "$LOCK" ) 2>/dev/null && break
  done
}
release_lock() { [[ -f $LOCK && $(cut -d' ' -f1 "$LOCK") == $$ ]] && rm -f "$LOCK"; }
# Top level, not inside take_lock: in zsh an EXIT trap set in a function fires when that function returns.
trap 'release_lock' EXIT
trap 'release_lock; exit 130' INT TERM
