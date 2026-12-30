#!/bin/zsh
# Step 6: frame rate and memory on the Simulator, against placeholder budgets [p]. ~1.5 min.
#   zsh perf.sh
# Memory: the game's footprint on this Mac (a Simulator app is a Mac process) after 20 s on each heavy screen.
# Frame rate: the forest's own test-mode log line (every 5 s: "hunt.fps <n> nodes <k>") and its GPU memory ("hunt.gpu").
# The Simulator draws with the Mac's GPU, so frame rate here is a smoke test only; the phone number is fungi-perf-test's job.
# Hangs over 250 ms: not measurable cheaply here (1-second fps averages hide them); listed as not checked.
source ${0:A:h}/common.sh
MEM_MB=${MEM_MB:-800}   # [p] footprint budget on the Simulator
FPS_MIN=${FPS_MIN:-50}  # [p] lowest forest fps line allowed
GPU_MB=${GPU_MB:-500}   # [p] forest GPU memory budget
booted && installed || { echo "COULD NOT CHECK: Simulator not booted or game not installed"; exit 2; }
sim_lock || exit 3; trap sim_unlock EXIT
for scr in hunt-day lab-breed market map-day; do
  T0=$(date '+%Y-%m-%d %H:%M:%S')
  launch -shot $scr; settle shot; sleep 20
  pid=$(app_pid)
  [[ -z $pid ]] && { echo "BUG? $scr: the game is not running after 20 s (see logscan)"; continue; }
  mb=$(footprint -p $pid 2>/dev/null | grep -m1 -iE 'phys_footprint|Footprint' | grep -oE '[0-9.]+ ?[MG]B' | head -1)
  [[ -z $mb ]] && mb="$(( $(ps -o rss= -p $pid) / 1024 )) MB (rss)"
  num=${mb%% *}; num=${num%MB}; num=${num%GB}; [[ $mb == *GB* ]] && num=$(( num * 1024 ))
  verdict=OK; (( ${num%.*} > MEM_MB )) && verdict=OVER
  echo "$verdict memory $scr: $mb (budget $MEM_MB MB [p])"
  if [[ $scr == hunt-day ]]; then
    L=$(xcrun simctl spawn "$UDID" log show --start "$T0" --style compact --predicate 'process == "MushroomGame" AND eventMessage BEGINSWITH "hunt."' 2>/dev/null)
    fps=(${(f)"$(print -r -- "$L" | grep -oE 'hunt\.fps [0-9]+' | awk '{print $2}')"})
    gpu=$(print -r -- "$L" | grep -oE 'hunt\.gpu [0-9.]+' | awk '{print $2}' | sort -n | tail -1)
    if (( ${#fps} )); then
      lo=${${(on)fps}[1]}; (( lo < FPS_MIN )) && v=OVER || v=OK
      echo "$v forest frame rate: lowest $lo fps over ${#fps} readings (budget >= $FPS_MIN [p]; Simulator only)"
    else echo "COULD NOT CHECK forest frame rate: no hunt.fps lines (they print only on the forest floor in test mode)"; fi
    [[ -n $gpu ]] && { (( ${gpu%.*} > GPU_MB )) && v=OVER || v=OK; echo "$v forest GPU memory: $gpu MB (budget $GPU_MB MB [p])"; }
  fi
done
xcrun simctl terminate "$UDID" "$BID" >/dev/null 2>&1
echo "NOT CHECKED: hangs over 250 ms [p], real-phone frame rate and memory (fungi-perf-test)"
