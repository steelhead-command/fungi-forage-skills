#!/bin/zsh
# Re-runs the game's Mac-side checks inside a fix worktree, with the flaky rule: a step that fails is re-run up to 3 more
# times; if a re-run passes it is FLAKY (reported, not hidden), if all fail it is FAIL. Nothing here builds for the
# Simulator, launches the app or plays a sound (run.sh renders sound in memory only).
#   zsh verify.sh <worktree> [swift-test-filter]
#   With a filter, the new test runs on its own first (the red/green proof), then everything.
# Full logs: night-run/fix-logs/<worktree name>/<step>-<try>.log. Summary: one line per step, then OVERALL.
# Exit 0 only when no step is FAIL.
WT=${1:A}; FILTER=${2:-}
[[ -d $WT/GameCore && -f $WT/App/Checks/run.sh ]] || { echo "Usage: zsh verify.sh <fix worktree> [swift-test-filter]"; exit 2; }
LOGS=${WT:h:h}/fix-logs/${WT:t}
mkdir -p "$LOGS"
SUMMARY=()
BAD=0

step() {   # step <name> <command...>
  local name=$1; shift
  local try=1
  while (( try <= 4 )); do
    local log=$LOGS/$name-$try.log
    if "$@" > "$log" 2>&1; then
      if (( try == 1 )); then SUMMARY+=("PASS   $name  ($log)"); else SUMMARY+=("FLAKY  $name  failed $((try-1))x, then passed  ($log)"); fi
      return 0
    fi
    (( try++ ))
  done
  SUMMARY+=("FAIL   $name  failed 4 of 4 runs  ($LOGS/$name-1.log)")
  BAD=1
}

if [[ -n $FILTER ]]; then
  # A filter that matches no test must not count as a pass.
  step new-test   zsh -c "cd '$WT/GameCore' && swift test --filter '$FILTER' 2>&1 | tee /dev/stderr | grep -qE 'Test run with [1-9][0-9]* tests? .*passed'"
fi
step gamecore-tests zsh -c "cd '$WT/GameCore' && swift test"
step app-checks     zsh "$WT/App/Checks/run.sh"

print -l -- $SUMMARY
# The headline numbers, so the report can quote them without opening the logs.
for f in $LOGS/gamecore-tests-*.log(Nom[1]) $LOGS/app-checks-*.log(Nom[1]); do
  echo "--- tail of ${f:t}"; grep -E "Test run with|tests? (passed|failed)|All checks passed|checks failed|^FAIL" "$f" | tail -8
done
if (( BAD )); then echo "OVERALL: FAIL"; exit 1; else echo "OVERALL: PASS"; fi
