#!/bin/zsh
# Copied unchanged from fungi-mushroom-builder/scripts/freeze_guard.zsh (Luke 29 Oct: one heavy job, freeze guard).
# freeze_guard: run a command and stop it before the Mac freezes.
#   zsh freeze_guard.zsh <cmd...>
# Every FMB_GUARD_EVERY seconds (default 3) it reads swap use and the kernel's memory-pressure level. If swap used is over
# FMB_SWAP_MB (default 2048 = 2 GB) or the pressure is critical (level 4), it stops the command (TERM, then KILL after 5 s)
# and exits 76 with a GUARD line. Otherwise it exits with the command's own code.
SWAP_MAX=${FMB_SWAP_MB:-2048}
EVERY=${FMB_GUARD_EVERY:-3}
"$@" &
pid=$!
stop() { pkill -TERM -P $pid 2>/dev/null; kill -TERM $pid 2>/dev/null; sleep 5; pkill -KILL -P $pid 2>/dev/null; kill -KILL $pid 2>/dev/null; }
trap 'stop; exit 130' INT TERM
while kill -0 $pid 2>/dev/null; do
  used=$(sysctl -n vm.swapusage | sed -E 's/.*used = ([0-9.]+)M.*/\1/'); used=${used%.*}
  lvl=$(sysctl -n kern.memorystatus_vm_pressure_level 2>/dev/null || echo 1)
  if (( ${used:-0} > SWAP_MAX )) || (( lvl >= 4 )); then
    echo "GUARD stopped the job: swap used ${used} MB (limit ${SWAP_MAX}), memory pressure level ${lvl} (4 = critical)"
    stop; exit 76
  fi
  sleep $EVERY
done
wait $pid
