#!/bin/zsh
# Step 3: touch tests on the Simulator, scripted. Each probe prints one line:
#   OK | BUG | COULD NOT CHECK  — <area> — <what happened>      (proof files in $RUN/touch/)
# A BUG line is re-run up to 3 times by the caller's flaky rule (TOUCH_ONLY=<probe> reruns one probe).
#   zsh touch.sh [barcode|shelf|tabs|background|all]
# Needs: the game installed on the booted Simulator, and the AXe command line (`axe`). Without axe it exits 4 and the
# agent runs the same probes by hand with the tool fungi-game-check's TOOLS.md names (steps in SKILL.md).
# Oracles: test mode writes the game to test-state.json after every action (a paid button must change it); a screen
# button must change the screenshot; a shelf strain's spoken label gains ", on the tray" once placed.
source ${0:A:h}/common.sh
command -v axe >/dev/null || { echo "COULD NOT CHECK — touch — no touch tool (axe) on this Mac; see SKILL.md step 3"; exit 4; }
booted && installed || { echo "COULD NOT CHECK — touch — Simulator not booted or game not installed"; exit 2; }
sim_lock || exit 3; trap sim_unlock EXIT
T=$RUN/touch; mkdir -p "$T"
D=${0:A:h}   # inside a zsh function $0 is the function's name, so the helpers are found from here
WHAT=${1:-all}; n=0

ui()   { axe describe-ui --udid "$UDID" > "$T/ui.json" 2>/dev/null; }
find_() { ui; python3 -I "$D/ui.py" "$T/ui.json" "$1"; }      # id cx cy w h label, one per line (ids starting with $1)
find_id() { find_ "$1" | awk -F'\t' -v i="$1" '$1 == i'; }   # exactly that id (shelf.1 is not shelf.12)
tap()  { axe tap -x "$1" -y "$2" --udid "$UDID" >/dev/null 2>&1; }
swipe() { axe swipe --start-x "$1" --start-y "$2" --end-x "$3" --end-y "$4" --duration "${5:-0.4}" --udid "$UDID" >/dev/null 2>&1; }
# Long press 0.6 s, then drag. shortcut: two axe calls (down, then swipe, then up) are assumed to act as one finger;
# if `axe touch --help` shows no --down/--up, the lift is not testable here: COULD NOT CHECK, never a BUG.
hold_drag() {
  axe touch -x "$1" -y "$2" --down --udid "$UDID" >/dev/null 2>&1 || return 9
  sleep 0.6; swipe "$1" "$2" "$3" "$4" 1.0
  axe touch -x "$3" -y "$4" --up --udid "$UDID" >/dev/null 2>&1
}
snap() { shot "$T/$1.png"; echo "$T/$1.png"; }   # labels are unique per probe; a rerun overwrites
statehash() { state | shasum | cut -c1-12; }
differs() { python3 -I "$D/pixdiff.py" "$1" "$2" "${2%.png}-diff.png" 0.3 >/dev/null; }   # exit 1 = screen changed
alive() { [[ -n $(app_pid) ]]; }
say() { echo "$1 — $2 — $3"; }
col() { print -r -- "$1" | cut -f$2; }   # one field of a ui.py line

# --- The Barcode bench: every button must do something (the "dead Barcode buttons"). ---
barcode() {
  # prefix|which ids count: the culture's Barcode, its Barcode + fingerprint, Barcode all, the arrows, two bench buttons
  local probes=('lab.strain.|[.]barcode$' 'lab.strain.|[.]both$' 'lab.barcode.all|.' 'lab.barcode.following|.'
                'lab.barcode.previous|.' 'lab.bench.shelf|.' 'lab.bench.breed|.')
  for p in $probes; do
    local want=${p%%|*} re=${p#*|}
    launch -shot lab-idle; settle shot
    local hit=$(find_ "$want" | awk -F'\t' -v r="$re" '$1 ~ r' | head -1)
    [[ -z $hit ]] && { say "COULD NOT CHECK" "Barcode bench" "no '$want' ($re) on screen (lab-idle); maybe absent by design"; continue; }
    local id=$(col "${hit}" 1) x=$(echo "$hit" | cut -f2) y=$(echo "$hit" | cut -f3)
    local s0=$(statehash) a=$(snap "bc-$id-before")
    tap $x $y; sleep 1.5
    local s1=$(statehash) b=$(snap "bc-$id-after")
    alive || { say BUG "Barcode bench" "the game closed after tapping $id (crash: see logscan) [$b]"; continue; }
    if [[ $s0 != $s1 ]]; then say OK "Barcode bench" "$id changed the game (coins or a read started)"
    elif ! differs $a $b; then say OK "Barcode bench" "$id changed the screen"
    else say BUG "Barcode bench" "$id at ($x,$y) did nothing: same game, same screen [$a -> $b]"; fi
  done
}

# --- The Breed shelf: scrolls, lifts a strain onto the tray, and never stays stuck (the "stuck shelf drag"). ---
shelf() {
  launch -shot lab-breed-one; settle shot   # #7 already on the tray; the shelf below it
  local rows=("${(@f)$(find_ lab.breed.shelf.)}") tray=$(find_ lab.breed.tray | head -1)
  (( ${#rows} >= 2 )) && [[ -n $tray ]] || { say "COULD NOT CHECK" "Breed shelf" "shelf or tray not on screen (${#rows} strains)"; return; }
  local first=${rows[1]} y=$(echo ${rows[1]} | cut -f3) x1=$(echo ${rows[1]} | cut -f2)
  local tx=$(echo $tray | cut -f2) ty=$(echo $tray | cut -f3)
  # 1. a sideways swipe scrolls the shelf (only meaningful when it overflows the screen)
  # overflows when an item sits past the 393-pt screen edge, or (if off-screen items are not listed) many are listed
  local last=$(echo ${rows[-1]} | cut -f2) over=0
  (( last > 393 || ${#rows} * 46 > 393 )) && over=1
  if (( over )); then
    swipe 300 $y 60 $y 0.3; sleep 1
    local x2=$(find_id "$(col "${first}" 1)" | cut -f2)
    [[ $x2 != $x1 ]] && say OK "Breed shelf" "a sideways swipe scrolls it" || say BUG "Breed shelf" "a sideways swipe does not scroll it [$(snap shelf-noscroll)]"
    swipe 60 $y 300 $y 0.3; sleep 1
  else say OK "Breed shelf" "all ${#rows} strains fit on screen; scrolling not needed (n/a)"; fi
  # 2. long press + drag a free strain onto the tray
  # the tray takes only the species already on it (a different one is refused by design): pick a free strain of that species
  local sp=$(printf '%s\n' $rows | grep 'on the tray' | head -1 | cut -f6 | sed 's/ #.*//')
  local free=$(printf '%s\n' $rows | grep -v 'on the tray' | awk -F'\t' -v s="$sp" 's == "" || index($6, s " #") == 1' | head -1)
  local fid=$(col "${free}" 1) fx=$(echo $free | cut -f2) fy=$(echo $free | cut -f3) a=$(snap shelf-before)
  hold_drag $fx $fy $tx $ty; local r=$?; sleep 1.5
  local b=$(snap shelf-after-drag)
  if (( r == 9 )); then say "COULD NOT CHECK" "Breed shelf" "the touch tool can't hold then drag"
  elif find_id "$fid" | grep -q 'on the tray'; then say OK "Breed shelf" "$fid lifted and placed on the tray"
  else say BUG "Breed shelf" "long-press-drag of $fid onto the tray did not place it [$a -> $b]"; fi
  # 3. after a drag, and after a cancelled drag (press, slide off down), the shelf still scrolls and taps
  launch -shot lab-breed-one; settle shot
  rows=("${(@f)$(find_ lab.breed.shelf.)}"); free=$(printf '%s\n' $rows | grep -v 'on the tray' | head -1)
  fx=$(echo $free | cut -f2); fy=$(echo $free | cut -f3)
  hold_drag $fx $fy $fx $((fy + 250)); sleep 1   # a drag dropped off the tray
  if (( over )); then
    x1=$(find_id "$(col "${rows[1]}" 1)" | cut -f2); swipe 300 $fy 60 $fy 0.3; sleep 1
    [[ $(find_id "$(col "${rows[1]}" 1)" | cut -f2) != $x1 ]] && say OK "Breed shelf" "still scrolls after a drag dropped off the tray" \
      || say BUG "Breed shelf" "stuck: after a drag dropped off the tray, the shelf no longer scrolls [$(snap shelf-stuck)]"
  fi
  a=$(snap shelf-tap-before); tap $fx $fy; sleep 1.5; b=$(snap shelf-tap-after)
  differs $a $b && say BUG "Breed shelf" "after a dropped drag, tapping a strain opens nothing [$a -> $b]" || say OK "Breed shelf" "a tap after a dropped drag still opens the strain"
  # 4. rapid taps on one strain: the game survives and shows one profile
  for i in {1..10}; do tap $fx $fy; done; sleep 1.5
  alive && say OK "Breed shelf" "10 rapid taps on a strain: still running [$(snap shelf-rapid)]" || say BUG "Breed shelf" "the game closed after 10 rapid taps on a strain"
}

# --- Tabs: rapid switching between all five. ---
tabs() {
  launch -tab home; settle
  local tb=("${(@f)$(find_ tab.)}")
  (( ${#tb} >= 5 )) || { say "COULD NOT CHECK" "tab bar" "tabs not on screen (${#tb})"; return; }
  for round in 1 2 3; do for t in $tb; do tap $(echo $t | cut -f2) $(echo $t | cut -f3); done; done; sleep 2
  alive && say OK "tab bar" "15 fast tab switches: still running [$(snap tabs-rapid)]" || say BUG "tab bar" "the game closed during fast tab switching"
}

# --- Leave and come back; dark mode while running. ---
background() {
  for scr in "lab-breed-one" "lab-idle" "hunt-day"; do
    launch -shot $scr; settle shot
    local pid=$(app_pid) a=$(snap bg-$scr-before)
    xcrun simctl launch "$UDID" com.apple.Preferences >/dev/null; sleep 3
    xcrun simctl launch "$UDID" "$BID" -testMode -soundOff -silent >/dev/null; sleep 3   # brings the running game back (flags only matter if it had died: stays silent)
    local b=$(snap bg-$scr-after)
    if [[ $(app_pid) != $pid ]]; then say BUG "leave and reopen ($scr)" "the game restarted instead of resuming (killed or crashed) [$b]"
    elif ! differs $a $b; then say BUG "leave and reopen ($scr)" "the screen came back different (check by eye: may be live animation) [$a -> $b]"
    else say OK "leave and reopen ($scr)" "same screen, same game"; fi
  done
  xcrun simctl ui "$UDID" appearance dark; sleep 2; local d=$(snap dark-mode); xcrun simctl ui "$UDID" appearance light
  alive && say OK "dark mode switch" "still running; look at [$d] for unreadable text" || say BUG "dark mode switch" "the game closed"
}

case ${TOUCH_ONLY:-$WHAT} in
  barcode) barcode ;; shelf) shelf ;; tabs) tabs ;; background) background ;;
  all) barcode; shelf; tabs; background ;;
  *) echo "Usage: zsh touch.sh [barcode|shelf|tabs|background|all]"; exit 2 ;;
esac
xcrun simctl terminate "$UDID" "$BID" >/dev/null 2>&1
