#!/bin/zsh
# The whole playthrough run in ONE lock job (W93).
#   zsh run.zsh <game worktree> <game derived data> <out folder> [<runner derived data>]
# Env: SIM=<udid> (default the MacBook's "iPhone 17 Pro EngineLab"), DEADLINE_MIN=<minutes from start, default 50>,
#      SKIP_BUILD=1 (reuse an .xctestrun already in <game derived data>), PT_EXTRA (extra launch args for walks,
#      default -debug), JOBS="t:<Class/test> w:<walk> ..." to run a subset in your own order,
#      FIRST_JOBS="t:<Class/test> ..." to put jobs in front of the default list.
# Run it under the lock, e.g. from a worktree:
#   FGC_WAIT=120 zsh .claude/skills/fungi-game-check/scripts/lock.zsh run mbp-w93-run1 zsh <this file> <wt> <dd> <out>
# Writes: <out>/logs/*.log, <out>/results/*.xcresult, <out>/stills/<stage>/*.png, <out>/timing.tsv,
#         <out>/tests.tsv (pass/fail per named touch test), <out>/pt-lines.txt (the walks' numbers lines),
#         <out>/console-errors.log, <out>/crashes/, <out>/perf-notes/, <out>/hashes.txt, <out>/NOT-WALKED.txt
# Finds only: it builds and runs, it never edits the game tree.
export PATH=/opt/homebrew/bin:$PATH
WT=${1:?worktree}; DD=${2:?derived data}; OUT=${3:?out folder}; RDD=${4:-${OUT:h}/dd}
SIM=${SIM:-YOUR-SIMULATOR-ID}
XB=/Applications/Xcode.app/Contents/Developer/usr/bin/xcodebuild
HERE=${0:A:h}; RUNNER=${HERE:h}/runner
BID=com.thundergrouse.fungifriends
START=$(date +%s); START_LOG=$(date '+%Y-%m-%d %H:%M:%S')
DEADLINE=$(( START + ${DEADLINE_MIN:-50} * 60 ))
mkdir -p "$OUT"/{logs,results,stills,crashes,perf-notes} "$RDD"
TIMING="$OUT/timing.tsv"; TESTS="$OUT/tests.tsv"; NOTW="$OUT/NOT-WALKED.txt"
print -r -- "step	seconds	result" > "$TIMING"; print -r -- "test	result	seconds" > "$TESTS"; : > "$NOTW"
stamp() { print -r -- "$1	$2	$3" >> "$TIMING"; print -r -- "$(date +%H:%M:%S) $1 $2s $3"; }
late() { (( $(date +%s) > DEADLINE )); }

# 0. Pick v3 hashes before
( cd "$WT" && shasum -a 256 Kit/Sources/Pick/PickV3.swift Kit/Sources/Pick/PickV3Support.swift Kit/Resources/Materials/Baked.usda ) | sed 's/^/before /' > "$OUT/hashes.txt"
ls -1 ~/Library/Logs/DiagnosticReports > "$OUT/crashes/before.txt" 2>/dev/null
xcrun simctl boot "$SIM" 2>/dev/null

# 1. One build-for-testing of the game (warm derived data: minutes)
t=$(date +%s)
if [[ -z $SKIP_BUILD ]]; then
  cd "$WT" || exit 1
  [[ -d MushroomGame.xcodeproj ]] || xcodegen generate > "$OUT/logs/xcodegen.log" 2>&1
  $XB build-for-testing -project MushroomGame.xcodeproj -scheme FungiV5 -destination "id=$SIM" -derivedDataPath "$DD" > "$OUT/logs/build-for-testing.log" 2>&1
  rc=$?
else rc=0; fi
XTR=$(ls -t "$DD"/Build/Products/FungiV5_*.xctestrun 2>/dev/null | head -1)
stamp build-for-testing $(( $(date +%s) - t )) "exit $rc xctestrun ${XTR:t}"
[[ -n $XTR ]] || { echo "no xctestrun: see $OUT/logs/build-for-testing.log"; grep -m5 'error:' "$OUT/logs/build-for-testing.log"; exit 1; }
APP="$DD/Build/Products/Debug-iphonesimulator/FungiV5.app"

# 2. The walk runner (own project, generated in a scratch copy of runner/, built in seconds)
t=$(date +%s)
rm -rf "$RDD/src"; mkdir -p "$RDD/src"; cp -R "$RUNNER"/ "$RDD/src/"
( cd "$RDD/src" && xcodegen generate > "$OUT/logs/runner-xcodegen.log" 2>&1 )
$XB build-for-testing -project "$RDD/src/FungiPlaythrough.xcodeproj" -scheme FungiPlaythrough -destination "id=$SIM" \
  -derivedDataPath "$RDD" > "$OUT/logs/runner-build.log" 2>&1
rc=$?; RXTR=$(ls -t "$RDD"/Build/Products/FungiPlaythrough_*.xctestrun 2>/dev/null | head -1)
stamp runner-build $(( $(date +%s) - t )) "exit $rc ${RXTR:t}"

# 3. One ordered list, most important first, so a deadline cuts the tail, not the lab:
#    t:<Class/test> = a named touch test of the game (its own install, its own result bundle, stills from attachments)
#    w:<walk>       = a stage walk of the runner against the installed game build (stills to stills/walks)
DEFAULT_JOBS="
t:W272DishMovesTouchTest/testIncubatorDishListStartsFoldedAndOpensOnTheTab
t:W272DishMovesTouchTest/testGreyedBedChipDoesNothing
t:W92HomeStaysTouchTest/testKeptHomeTheYardDoorOpensAtOnceAfterAForest
t:W92HomeStaysTouchTest/testLetHomeGoFlagIsTheBehaviourBeforeW92
t:W92HomeStaysTouchTest/testTheDemoRowStill
t:W261SendTouchTest/testSendToIncubatorWithAndWithoutALabel
t:W270ReadyToCutTouchTest/testRowPickThenTagSpotTakesThePlateToTheHoodNotTheFridge
t:W270ReadyToCutTouchTest/testToFridgeAsksBeforeMovingThePlate
t:W214CarryTouchTest/testCarryADishByHandToAFridgeShelfAndReadItsLabel
t:W214CarryTouchTest/testNoWordsFreezerWalkThenTubeLabelAndThawWithNoSlip
t:W214TubeTouchTest/testTubeMadeAtTheHoodCarriedAndDroppedIntoAHole
t:LabTouchTest/testAgarChipFillsFiveDishesAndAPlatedDishGoesToTheIncubator
t:LabTouchTest/testGrowBagFromTheFridgeIsInoculatedAtTheHood
t:LabTouchTest/testSporeSyringeFromAPrintIntoABag
t:W263BreedInoculateTouchTest/testIntoAGrowBedFromTheBand
t:W263BreedInoculateTouchTest/testIntoASpawnBagFromTheBand
t:LabSyringeSealTouchTest/testTheSyringeBagWaitsForTheNeckSwipeThenSeals
t:W244BedPullTouchTest/testPullAWholeFlushAtTheStrawBed
t:W95GardenSlabsTouchTest/testBirdsEyeYardAfterAForestTrip
w:testP_LabDishPath
w:testA_TravelAndMapAfterYard
w:testI_RealYardMemory
t:W212cCrossDishTouchTest/testCrossDishFourStatesIsolateAndFlick
t:DNABenchTouchTest/testZoomToTheDNABenchAndWalkItToALatchedRun
t:LoopTouchTest/testMapToStandToStorageAndBack
t:DemoTouchTest/testDemoOpensNordmarkaAndTheLabAndSpendsNothing
t:HomeTouchTest/testCottageAndYard
w:testK_BackgroundAndReturn
w:testE_GrowRooms
t:LogBedTouchTest/testDrillPlugWaxByTouchInoculatesOnceAtTheLastWax
t:ChipBedTouchTest/testThreeRoundsByTouchOnTheWoodChipBed
t:FarmStandTouchTest/testACrateSellsAfterTheWait
w:testF_LabRelaunch
w:testC_RelaunchMidStep
w:testM_DoubleTap
w:testJ_RealYardStations
t:LabTouchTest/testStorageToLabAndEveryStation
t:MapReturnTouchTest/testEveryWayBackLandsOnTheCottageTableMap
t:HomeTouchTest/testOutbuildingCartAndBagHarvest
t:W270ReadyToCutTouchTest/testRefusedMenuReadyToCutShowsItsWords
t:LabBagSealTouchTest/testASwipeAcrossTheNeckSealsTheBagAndItRidesToTheTrolley
w:testN_CrateDoubleTap
w:testG_TravelPairs
w:testB_TapsDuringGlides
"
JOBS=(${=FIRST_JOBS} ${=${JOBS:-$DEFAULT_JOBS}})   # FIRST_JOBS: run these before the list (a card in this build only)
mkdir -p "$OUT/stills/walks"
for J in $JOBS; do
  kind=${J%%:*}; T=${J#*:}
  if late; then print -r -- "$J: past the deadline" >> "$NOTW"; continue; fi
  n=${T//\//.}; t=$(date +%s); rm -rf "$OUT/results/$n.xcresult"
  if [[ $kind == t ]]; then
    $XB test-without-building -xctestrun "$XTR" -destination "id=$SIM" -only-testing:"FungiV5UITests/$T" \
      -resultBundlePath "$OUT/results/$n.xcresult" > "$OUT/logs/test-$n.log" 2>&1
    rc=$?; s=$(( $(date +%s) - t )); r=$([[ $rc == 0 ]] && echo passed || echo FAILED)
    print -r -- "$T	$r	$s" >> "$TESTS"; stamp "test $T" $s $r
    mkdir -p "$OUT/stills/tests/$n"
    xcrun xcresulttool export attachments --path "$OUT/results/$n.xcresult" --output-path "$OUT/stills/tests/$n" > /dev/null 2>&1
  else
    [[ -n $RXTR ]] || { print -r -- "$J: the runner did not build (logs/runner-build.log)" >> "$NOTW"; continue; }
    xcrun simctl install "$SIM" "$APP"   # the touch tests reinstall their own copy; walks drive this build
    TEST_RUNNER_PT_OUT="$OUT/stills/walks" TEST_RUNNER_PT_EXTRA="${PT_EXTRA:--debug}" \
      $XB test-without-building -xctestrun "$RXTR" -destination "id=$SIM" -only-testing:"PTWalks/Walks/$T" \
      -resultBundlePath "$OUT/results/$n.xcresult" > "$OUT/logs/walk-$T.log" 2>&1
    rc=$?; stamp "walk $T" $(( $(date +%s) - t )) "exit $rc"
    grep -h '^PT|' "$OUT/logs/walk-$T.log" >> "$OUT/pt-lines.txt"
  fi
  print -r -- "$(date +%H:%M:%S) mem $(vm_stat | awk '/free/ {print $3*16/1024 " MB free"}')" >> "$OUT/logs/host-mem.log"
done

# 4. After: console, crash reports, perf notes, hashes, contact sheet
t=$(date +%s)
# the game logs inside the Simulator, not on the Mac: ask the Simulator's own log (run 1 read the Mac's and found 0 lines)
# only the game's own error and fault lines (no test runner: console-scan.zsh says why), plus a count per message
xcrun simctl spawn "$SIM" log show --start "$START_LOG" --style compact \
  --predicate 'process == "FungiV5" AND (messageType == error OR messageType == fault)' 2>/dev/null \
  | zsh "$HERE/console-scan.zsh" "$OUT"
ls -1 ~/Library/Logs/DiagnosticReports > "$OUT/crashes/after.txt" 2>/dev/null
for f in $(comm -13 "$OUT/crashes/before.txt" "$OUT/crashes/after.txt"); do
  [[ $f == *FungiV5* || $f == *Fungi* ]] && cp ~/Library/Logs/DiagnosticReports/$f "$OUT/crashes/"
done
C=$(xcrun simctl get_app_container "$SIM" $BID data 2>/dev/null)
# the notes file keeps every run in this app container: the report reads only notes after the run's start (UTC)
[[ -n $C ]] && find "$C" -name 'perf-notes*.jsonl' -exec cp {} "$OUT/perf-notes/" \; 2>/dev/null
print -r -- "$(date -u -r $START +%Y-%m-%dT%H:%M:%S)" > "$OUT/perf-notes/run-start-utc.txt"
( cd "$WT" && shasum -a 256 Kit/Sources/Pick/PickV3.swift Kit/Sources/Pick/PickV3Support.swift Kit/Resources/Materials/Baked.usda ) | sed 's/^/after /' >> "$OUT/hashes.txt"
python3 -I "$HERE/sheet.py" "$OUT/stills" "$OUT/sheet.jpg" > "$OUT/logs/sheet.log" 2>&1
stamp after $(( $(date +%s) - t )) "console $(wc -l < "$OUT/console-errors.log") lines, crashes $(ls "$OUT/crashes" | grep -vc '\.txt$')"
stamp total $(( $(date +%s) - START )) done
xcrun simctl shutdown all
