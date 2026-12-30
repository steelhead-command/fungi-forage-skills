#!/bin/zsh
# run_heavy: every Blender run of this skill goes through here: the one-heavy-job lock (fungi-game-check lock.zsh) +
# the freeze guard (stops the job if swap passes 2 GB or memory pressure turns critical). Copied from
# fungi-mushroom-builder/scripts/run_heavy.zsh; only the log folder and the line filter differ.
#   zsh run_heavy.zsh <job> <script.py> -- <script args>
# The script is one of this folder's (look_test.py, build_kit.py, place_mushrooms.py) or an absolute path. Prints the
# script's CHECK/FLAG/STOP lines and the last 15 log lines on a failure; the full log goes to
# Art/forest/stands/_logs/<job>-<stamp>.log. Exit: the script's code, 75 = BUSY (lock held; FGC_WAIT=<minutes> to
# wait), 76 = stopped by the freeze guard.
HERE=${0:A:h}
APP=${HERE:h:h:h:h}
LOCKSH=$APP/.claude/skills/fungi-game-check/scripts/lock.zsh
BLENDER=${FFS_BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
job=$1; script=$2; shift 2
[[ $script == /* ]] || script=$HERE/$script
[[ -n $job && -f $script ]] || { echo "usage: zsh run_heavy.zsh <job> <script.py> -- <args>"; exit 2; }
[[ -f $LOCKSH ]] || { echo "STOP no lock script at $LOCKSH"; exit 2; }
LOGS=${FFS_STANDS:-$APP/Art/forest/stands}/_logs
mkdir -p $LOGS
log=$LOGS/$job-$(date +%Y%m%d-%H%M%S).log
zsh $LOCKSH run ffs-$job zsh $HERE/freeze_guard.zsh $BLENDER -b --factory-startup --python-exit-code 1 --python $script "$@" > $log 2>&1
rc=$?
grep -E '^(CHECK|PASS|WARN|FAIL|FLAG|STOP|BUSY|GUARD|PAIR|LAYOUT|Traceback|Error)' $log | head -60
(( rc == 0 )) && ! grep -q '^FFS_DONE' $log && { rc=1; echo "FAIL no FFS_DONE line: the script stopped early"; }
(( rc != 0 )) && { echo "--- exit $rc; last lines of $log"; tail -15 $log; }
echo "log: $log"
exit $rc
