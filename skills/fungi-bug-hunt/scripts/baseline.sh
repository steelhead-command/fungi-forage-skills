#!/bin/zsh
# Step 1 fallback, when the fungi-game-check skill is missing: the game-rule tests and the whole App/Checks self-check,
# each under the flaky rule. No build, no Simulator. About 3-4 min.
source ${0:A:h}/common.sh
sim_lock || exit 3; trap sim_unlock EXIT   # swift build counts as a heavy job too
zsh ${0:A:h}/rerun.sh gamecore-tests zsh -c "cd '$APP/GameCore' && swift test"
LOG=$RUN/rerun-gamecore-tests-1.log
grep -hE 'Test run with [0-9]+ tests|tests? passed|Executed [0-9]+ tests' "$RUN"/rerun-gamecore-tests-*.log 2>/dev/null | tail -1 | cut -c1-200
zsh ${0:A:h}/rerun.sh app-checks zsh "$APP/App/Checks/run.sh"
grep -c '^ok' "$RUN/rerun-app-checks-1.log" | sed 's/^/ok lines in the self-check: /'
