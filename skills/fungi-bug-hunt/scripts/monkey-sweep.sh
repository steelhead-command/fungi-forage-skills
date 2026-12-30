#!/bin/zsh
# Step 2: seeded random play. The game's monkey flows read MONKEY_SEED (default 1) and MONKEY_FLOWS (default 20); each
# seed plays MONKEY_FLOWS runs of 200 steps (run k uses seed + k*7919). No locked file is touched.
#   zsh monkey-sweep.sh [N seeds, default 5] [first seed, default 1]
# About 75 s per seed (each run compiles the checks and type-checks every screen). Seeds go 1, 1001, 2001...
# Covers: the forest (drop-ins, picks, close-ups, back mid-pull, background mid-flight, tab jumps, reduce motion) and the
# game rules behind Lab, Breed, Barcode, Grow and Market, called through the store. Does NOT touch the Lab's or Breed's
# screens (no shelf drag, no bench buttons): that is step 3.
source ${0:A:h}/common.sh
sim_lock || exit 3; trap sim_unlock EXIT   # swift build counts as a heavy job too
N=${1:-5}; S=${2:-1}
for i in $(seq 0 $((N - 1))); do
  seed=$((S + i * 1000))
  MONKEY_SEED=$seed NO_RERUN=${NO_RERUN:-0} zsh ${0:A:h}/rerun.sh monkey-seed-$seed zsh "$APP/App/Checks/run.sh" monkey
  grep -h 'M1 random App flows' "$RUN/rerun-monkey-seed-$seed-1.log" | cut -c1-200
  grep -h -A12 'M1 random App flows' "$RUN/rerun-monkey-seed-$seed-1.log" | grep -E '^run [0-9]+:' | cut -c1-240 | head -5
done
