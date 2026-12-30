#!/bin/zsh
# sim: build for the iPhone 16 Simulator, install, screenshot every tab in test mode, then leave the game open on one tab.
#   zsh sim.zsh [tab] [extra launch flags...]     tab: forest|lab|garden|guide|market|home (default forest)
#   e.g. zsh sim.zsh lab -night -rain
#   FGC_NOBUILD=1 zsh sim.zsh ...   skip xcodegen + build, reuse the last Simulator build
#   FGC_WAITS=8                     seconds each tab gets to draw before its screenshot
# Every launch is -testMode -soundOff -silent (nothing plays out loud). Shots: night-run/check-shots/<stamp>/<tab>.png
source ${0:A:h}/common.zsh
TAB=${1:-forest}; shift 2>/dev/null; EXTRA=("$@")
TABS=(forest lab garden guide market home)   # the 5-tab bar (SpruceTabBar) plus the home page
SHOTS=$NR/check-shots/$STAMP; DD=$NR/dd/sim$APPTAG; LOG=$LOGDIR/$STAMP-sim-build.log
APPBIN=$DD/Build/Products/Debug-iphonesimulator/MushroomGame.app
take_lock sim-check

if [[ -z $FGC_NOBUILD ]]; then
  (cd "$APP" && xcodegen generate -q) > "$LOG" 2>&1 || { echo "FAIL  xcodegen generate"; tail -5 "$LOG"; exit 1; }
  (cd "$APP" && xcodebuild build -project MushroomGame.xcodeproj -scheme MushroomGame -configuration Debug \
     -destination "id=$SIM_UDID" -derivedDataPath "$DD" -quiet) >> "$LOG" 2>&1
  RC=$?
  ERR=$(grep -c ' error: ' "$LOG"); WARN=$(grep -c ' warning: ' "$LOG")
  if (( RC )); then echo "FAIL  Simulator build ($ERR errors, $WARN warnings). First errors:"; grep -m5 ' error: ' "$LOG" | sed "s|$APP/||" | cut -c1-240 | sed 's/^/      /'; echo "      full log: $LOG"; exit 1; fi
  echo "PASS  Simulator build ($WARN warnings)"
fi
[[ -d $APPBIN ]] || { echo "FAIL  no built app at $APPBIN (run without FGC_NOBUILD)"; exit 1; }

xcrun simctl boot $SIM_UDID 2>/dev/null; xcrun simctl bootstatus $SIM_UDID -b > /dev/null 2>&1
xcrun simctl install $SIM_UDID "$APPBIN" || { echo "FAIL  install on the Simulator"; exit 1; }
mkdir -p "$SHOTS"

shoot() {   # shoot <tab> <png>: fresh launch on that tab, wait, screenshot, check it is alive and not blank
  xcrun simctl terminate $SIM_UDID $BUNDLE > /dev/null 2>&1
  xcrun simctl launch $SIM_UDID $BUNDLE -testMode -soundOff -silent -tab $1 "${EXTRA[@]}" > /dev/null 2>&1 || { echo "FAIL  $1: launch failed"; return 1; }
  sleep ${FGC_WAITS:-8}
  xcrun simctl io $SIM_UDID screenshot "$2" > /dev/null 2>&1 || { echo "FAIL  $1: screenshot failed"; return 1; }
  local alive=$(xcrun simctl spawn $SIM_UDID launchctl list 2>/dev/null | grep -c "UIKitApplication:$BUNDLE")
  local kb=$(( $(stat -f %z "$2") / 1024 ))
  if (( ! alive )); then echo "FAIL  $1: the game was not running at screenshot time (crash?) - $2"; return 1; fi
  if (( kb < 60 )); then echo "WARN  $1: screenshot only ${kb} KB, may be blank - $2"; return 0; fi
  echo "ok    $1 (${kb} KB)"
}
BAD=0
for t in $TABS; do shoot $t "$SHOTS/$t.png" || BAD=1; done
xcrun simctl launch $SIM_UDID $BUNDLE -testMode -soundOff -silent -tab $TAB "${EXTRA[@]}" > /dev/null 2>&1   # left open for touch tests
echo "Shots: $SHOTS"
echo "Left running: the game on $TAB, test mode, sound off, Simulator $SIM_UDID (open -a Simulator to watch)"
exit $BAD
