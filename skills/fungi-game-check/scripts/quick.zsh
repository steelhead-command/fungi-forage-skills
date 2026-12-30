#!/bin/zsh
# quick: the rule tests (GameCore swift test) and the app self-check (App/Checks/run.sh), summarised.
#   zsh quick.zsh              both
#   zsh quick.zsh core         rule tests only
#   zsh quick.zsh app [part]   run.sh only (part: flow|art|sound|monkey|theme|garden|lab)
# Full logs go to night-run/check-logs/; only counts and the first failure are printed.
# Flaky rule: a failing step is re-run up to 3 more times; if a re-run passes it is reported FLAKY, not PASS.
source ${0:A:h}/common.zsh
WHAT=${1:-both}; PART=${2:-}
take_lock "quick-$WHAT"
OVERALL=0

summ_core() {   # $1 log
  local passed=$(grep -cE '^􁁛|✔ Test .* passed' "$1"); local failed=$(grep -cE '^􀢄|✘ Test .* (failed|recorded an issue)' "$1")
  local line=$(grep -E 'Test run with [0-9]+ tests' "$1" | tail -1)
  echo "${line:-rule tests: $passed passed, $failed failed (no Swift Testing total line)}"
  grep -m3 -E '✘|error:|Fatal error|failed' "$1" | cut -c1-240 | sed 's/^/      /'
}
summ_app() {
  local ok=$(grep -c '^ok ' "$1"); local fail=$(grep -c '^FAIL' "$1")
  echo "app checks: $ok ok lines, $fail FAIL lines$(grep -q 'Mac Catalyst type-check of every screen (Swift 6): OK' "$1" && echo ', Catalyst type-check OK')$(grep -q 'All checks passed' "$1" && echo ', "All checks passed."')"
  grep -m3 -E '^FAIL|error:|Fatal error' "$1" | cut -c1-240 | sed 's/^/      /'
}

# step <name> <summariser> <dir> <cmd...>: run, and on failure re-run up to 3 times (flaky rule).
step() {
  local name=$1 summ=$2 dir=$3; shift 3
  local log=$LOGDIR/$STAMP-$name.log try rc
  for try in 1 2 3 4; do
    (cd "$dir" && "$@") > "$log.$try" 2>&1; rc=$?
    if (( rc == 0 )); then
      if (( try == 1 )); then echo "PASS  $name: $($summ "$log.$try" | head -1)"
      else echo "FLAKY $name: failed on run 1, passed on run $try. First failure was:"; $summ "$log.1" | sed 's/^/  /'; fi
      return 0
    fi
    (( try == 1 )) && echo "..    $name failed once (exit $rc); re-running up to 3 times (flaky rule)"
  done
  echo "FAIL  $name: failed all 4 runs (exit $rc). $($summ "$log.1" | head -1)"; $summ "$log.1" | tail -n +2
  echo "      full log: $log.1"
  OVERALL=1
}

[[ $WHAT == both || $WHAT == core ]] && step core-tests summ_core "$APP/GameCore" swift test
[[ $WHAT == both || $WHAT == app ]] && step app-checks${PART:+-$PART} summ_app "$APP" zsh App/Checks/run.sh $PART
exit $OVERALL
