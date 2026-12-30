#!/bin/zsh
# The flaky rule: run a check; if it fails, run it again up to 3 times.
#   zsh rerun.sh <name> <command...>
# Prints one verdict line: PASS | FLAKY (failed once, passed on rerun k) | FAIL (failed 4 of 4), plus the summary of
# the first failing log. Logs: $RUN/rerun-<name>-<try>.log
source ${0:A:h}/common.sh
NAME=$1; shift
for try in 1 2 3 4; do
  LOG=$RUN/rerun-$NAME-$try.log
  if "$@" > "$LOG" 2>&1; then
    (( try == 1 )) && echo "PASS  $NAME" || echo "FLAKY $NAME: failed on try 1, passed on try $try (of up to 4)"
    exit 0
  fi
  (( try == 1 )) && FIRST=$LOG
  (( try == 1 )) && [[ ${NO_RERUN:-} == 1 ]] && break
done
echo "FAIL  $NAME: failed $try of $try tries"
summ "$FIRST"
exit 1
