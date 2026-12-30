#!/bin/zsh
# lock: the one-heavy-job lock, for any other heavy job (a Blender render, a hand-run xcodebuild, a Simulator session).
#   zsh lock.zsh status              who holds it (clears a stale one)
#   zsh lock.zsh run <job> <cmd...>  hold the lock while cmd runs (FGC_WAIT=<minutes> to wait for a busy lock)
source ${0:A:h}/common.zsh
case $1 in
  status)
    if [[ -f $LOCK ]]; then
      pid=$(cut -d' ' -f1 "$LOCK")
      if kill -0 $pid 2>/dev/null; then echo "held: $(cat "$LOCK")"; else echo "stale, cleared: $(cat "$LOCK")"; rm -f "$LOCK"; fi
    else echo "free"; fi
    { pgrep -lf '(^|/)xcodebuild( |$)' | grep -v -- '-runFirstLaunch'; pgrep -lf '^[^ ]*[Bb]lender.*( -b |--background)'; } | sed 's/^/running heavy process: /' ;;
  run)
    [[ -n $2 && -n $3 ]] || { echo "usage: zsh lock.zsh run <job> <cmd...>"; exit 2; }
    take_lock $2; shift 2; "$@" ;;
  *) echo "usage: zsh lock.zsh status | run <job> <cmd...>"; exit 2 ;;
esac
