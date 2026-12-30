#!/bin/zsh
# truth_shoot.zsh - forest-light skill: take the real-game stills for a truth check (before, and with a delivery).
#
#   zsh truth_shoot.zsh <delivery folder> <plan file> <tag> --worktree <game worktree> --scratch <scratch folder> --sim <Simulator id> [switches]
#   zsh truth_shoot.zsh ... --check-only     every check before the first build, then stop (builds nothing, launches nothing)
#   zsh truth_shoot.zsh --selftest           the whole flow on a made-up folder with made-up build tools (no build, no Simulator)
#
# What it does, in this order (from W1086's shoot.zsh and the swap steps of RESULT-W1085 line 29 and RESULT-W1086 lines 74 to 83):
#   1. Checks before anything is written: disk, the delivery's sums, which delivery files differ from the game's (only
#      the swap files may), the worktree (HEAD, git status, locked files), the Simulator (must exist and be shut down),
#      the driver (every launch -silent -soundOff), the plan (how many stills), the scratch folder (never overwrites).
#   2. Builds the game as it is into the scratch folder and keeps a copy of the app.
#   3. ONE step: puts the delivery's files into the worktree, builds, and puts the game's files back with
#      `git checkout --`. The put-back also runs if the build fails or the script is stopped. Keeps a copy of that app.
#   4. Builds once more from the restored tree; it must hold the same forest file as step 2. Checks the worktree again.
#   5. Builds the stored driver in the scratch folder, starts the Simulator, shoots the plan on both app copies:
#      stills <scratch>/shots/<before tag>_<name>.png and <scratch>/shots/<tag>_<name>.png.
#   6. Leaves the Simulator with the game-line build installed and shut down; deletes its own build folders; checks
#      the worktree a last time; prints how many stills it made.
#
# Switches (every path and name is an argument; the defaults are the values W1086 used, marked [p]):
#   --worktree <path>        the game worktree to build from (needed)
#   --scratch <path>         where builds, app copies, stills and logs go; must not hold dd, drvdd, apps or driver (needed)
#   --sim <id>               the Simulator's id (needed); it must be shut down when the script starts
#   --bundle <id>            the game's bundle id                        [p] com.thundergrouse.fungiforage
#   --stand <id>             the forest                                  [p] D1S1
#   --stand-folder <rel>     the forest's folder in the worktree         [p] FungiForage/Stands/oregon_<stand>
#   --swap-files "<a> <b>"   the only files that may differ, forest file first   [p] oregon_<stand>_patch.usdz oregon_<stand>_scene.json
#   --files-dir <path>       where the delivery's files lie              [p] <delivery folder>/engine
#   --sums <file>            the delivery's sums file                    [p] the one SHA256SUMS*.txt in the delivery folder
#   --project <rel>  --scheme <name>  --app-name <name>  --config <name> [p] MushroomGame.xcodeproj, FungiForage, FungiForage, Debug
#   --driver <path>          the stored driver folder                    [p] ../truth_driver beside this script
#   --driver-plan-file <rel> the driver file that reads a plan           [p] Drive_w1086.swift
#   --driver-scheme <name>  --driver-test <name>                         [p] W1081Driver, DrvTests/Drive/testPlan
#   --locked "<a> <b> <c>"   locked files, checked before and after      [p] PickV3.swift, PickV3Support.swift, Baked.usda
#   --allow-untracked "<a>"  what `git status` may show                  [p] build/
#   --head <hash>            stop unless the worktree's HEAD starts with this
#   --before-tag <name>      the name of the before stills               [p] base
#   --min-free-mb <n>        stop under this much free disk              [p] 50000
#   --busy-check off         do not stop when another xcodebuild is running
#   --keep-builds            keep the build folders and app copies (about 1.7 GB an app)
#
# Rules it keeps: MacBook only; the Simulator only, never a phone; it never mutes or unmutes the Mac (the driver's
# launches carry -silent -soundOff and the script stops if the driver's text does not); it changes no file in the
# worktree for longer than the swap step; it stops only what it started. Hold the seat and the one-heavy-job lock
# first, with the lock script of the game's MAIN checkout, never the worktree's own copy:
#   FGC_WAIT=0 zsh <main checkout>/.claude/skills/fungi-game-check/scripts/lock.zsh run truth-shoot zsh truth_shoot.zsh ...
# (the main checkout is the folder that holds the worktree's shared .git; the script prints the whole line among its
# checks). A worktree's own copy of lock.zsh works out the game folder from where it lies, so from night-run/wt/<name>
# it watches night-run/wt/night-run/.heavy-job.lock and would not see a job that holds the game's lock (W1095).
# It cannot hold a build to 2 GB of memory (xcodebuild is not its own); its own work is small.
# TRUTH_XCODEBUILD, TRUTH_XCRUN, TRUTH_XCODEGEN name other tools to call (the self-test's made-up ones).
#
# Exit: 0 done (or --check-only passed), 1 a check failed after work began, 2 stopped before any work or NOTHING
# MEASURED (no stills), 3 too little disk, 130 stopped from outside (files put back).

emulate -R zsh
setopt pipe_fail

SELF=${0:A}; HERE=${SELF:h}
XCODEBUILD=${TRUTH_XCODEBUILD:-xcodebuild}; XCRUN=${TRUTH_XCRUN:-xcrun}; XCODEGEN=${TRUTH_XCODEGEN:-xcodegen}

say()     { print -r -- "$*" }
usage()   { sed -n '2,/^$/p' "$SELF" | sed 's/^# \{0,1\}//' }
sha()     { shasum -a 256 "$1" 2>/dev/null | cut -c1-64 }
free_mb() { df -m / | tail -1 | awk '{print $4}' }

# --------------------------------------------------------------------------------------------- the self-test
selftest() {
  local T W fails=0 RC; local -a ENVS
  T=$(mktemp -d "${TMPDIR:-/tmp}/forest light shoot selftest.XXXXXX") || return 2     # a space in the path, on purpose
  expect() {  # <label> <got> <want>
    if [[ $2 == $3 ]]; then say "  ok     $1"; else say "  WRONG  $1 (got '$2', want '$3')"; (( fails++ )); fi
  }
  fresh() {   # a made-up game worktree, delivery, driver, plan and build tools
    rm -rf "$T"/*(N); mkdir -p "$T/wt/Stands/oregon_T1" "$T/wt/lock" "$T/wt/build" "$T/wt/Game.xcodeproj" "$T/delivery/engine" "$T/driver/Host" "$T/driver/UITests" "$T/bin" "$T/state"
    W="$T/wt"
    print "the game's forest" > "$W/Stands/oregon_T1/oregon_T1_patch.usdz"; print '{"scene": "game"}' > "$W/Stands/oregon_T1/oregon_T1_scene.json"
    print '{"spots": 1}' > "$W/Stands/oregon_T1/oregon_T1_spots.json"
    print "locked a" > "$W/lock/a.swift"; print "locked b" > "$W/lock/b.usda"; print "Game.xcodeproj/" > "$W/.gitignore"; print "left over" > "$W/build/old.log"
    git -C "$W" init -q && git -C "$W" add .gitignore Stands lock && git -C "$W" -c user.name=selftest -c user.email=selftest@example.invalid commit -q -m "made-up game"
    print "the delivery's forest" > "$T/delivery/engine/oregon_T1_patch.usdz"; print '{"scene": "delivery"}' > "$T/delivery/engine/oregon_T1_scene.json"
    cp "$W/Stands/oregon_T1/oregon_T1_spots.json" "$T/delivery/engine/"
    ( cd "$T/delivery/engine" && shasum -a 256 oregon_T1_* > ../SHA256SUMS_T.txt )
    print "name: FakeDriver" > "$T/driver/project.yml"; print "// host" > "$T/driver/Host/App.swift"; print "// the plain driver" > "$T/driver/UITests/Drive.swift"
    print 'let bid = "local.fake.game"\napp.launchArguments = ["-silent", "-soundOff", "-stand", "T1"]\nfunc testPlan() {}' > "$T/driver/Drive_w1086.swift"
    print "L view 1\nT one 2 0\nA two 1.0 -0.2 31\n# a note\nS three" > "$T/plan.txt"
    print Shutdown > "$T/state/sim"
    cat > "$T/bin/xcodebuild" <<'EOF'
#!/bin/zsh
# made-up xcodebuild for truth_shoot.zsh --selftest: it builds nothing.
ST=$FAKE_STATE; kind=build; dd=
for (( i = 1; i <= $#; i++ )); do case ${argv[i]} in build-for-testing|test-without-building) kind=${argv[i]} ;; -derivedDataPath) dd=${argv[i+1]} ;; esac; done
case $kind in
  build)
    n=$(( $(cat "$ST/builds" 2>/dev/null || echo 0) + 1 )); echo $n > "$ST/builds"
    echo "$n $(shasum -a 256 "$FAKE_STAND/$FAKE_FOREST" | cut -c1-12)" >> "$ST/build_log"
    if [[ $FAKE_HANG_AT == $n ]]; then : > "$ST/in_swap"; sleep 6; exit 0; fi
    if [[ $FAKE_FAIL_AT == $n ]]; then echo "made-up build error"; exit 65; fi
    app="$dd/Build/Products/Debug-iphonesimulator/Fake.app"; rm -rf "$app"; mkdir -p "$app"; cp -R "$FAKE_STAND" "$app/" ;;
  test-without-building)
    [[ -n $FAKE_NO_SHOTS ]] && exit 0
    while read -r c name rest; do case $c in T|A|S) echo "made-up still" > "$TEST_RUNNER_DRV_OUT/${TEST_RUNNER_DRV_TAG}_$name.png"; echo "DRV|$TEST_RUNNER_DRV_TAG|SHOT $name: made up" ;; esac; done < "$TEST_RUNNER_DRV_PLAN" ;;
esac
exit 0
EOF
    cat > "$T/bin/xcrun" <<'EOF'
#!/bin/zsh
# made-up xcrun simctl for truth_shoot.zsh --selftest: there is no Simulator.
ST=$FAKE_STATE; [[ $1 == simctl ]] || exit 0; shift
case $1 in
  list) echo "== Devices =="; echo "    Made-up Phone (FAKE-SIM-0001) ($(cat "$ST/sim"))" ;;
  boot) echo Booted > "$ST/sim" ;;
  shutdown) echo Shutdown > "$ST/sim" ;;
  install) rm -rf "$ST/installed.app"; cp -R "$3" "$ST/installed.app"; cat "$ST/sim" >> "$ST/install_log" ;;
  get_app_container) echo "$ST/installed.app" ;;
esac
exit 0
EOF
    cat > "$T/bin/xcodegen" <<'EOF'
#!/bin/zsh
mkdir -p "$(sed -n 's/^name: *//p' project.yml | head -1).xcodeproj"
EOF
    chmod +x "$T/bin/xcodebuild" "$T/bin/xcrun" "$T/bin/xcodegen"
    ENVS=(TRUTH_XCODEBUILD="$T/bin/xcodebuild" TRUTH_XCRUN="$T/bin/xcrun" TRUTH_XCODEGEN="$T/bin/xcodegen" FAKE_STATE="$T/state" FAKE_STAND="$W/Stands/oregon_T1" FAKE_FOREST=oregon_T1_patch.usdz)
  }
  run_case() {   # run_case [more env or switches...]: runs this script on the made-up world; output in $T/out.txt, code in RC
    local more=() sw=() a
    for a in "$@"; do if [[ $a == FAKE_* ]]; then more+=("$a"); else sw+=("$a"); fi; done
    env $ENVS $more zsh "$SELF" "$T/delivery" "$T/plan.txt" roundx --worktree "$W" --scratch "$T/scratch" --sim FAKE-SIM-0001 --bundle local.fake.game \
      --stand T1 --stand-folder Stands/oregon_T1 --project Game.xcodeproj --scheme Fake --app-name Fake --driver "$T/driver" \
      --locked "lock/a.swift lock/b.usda" --busy-check off $sw > "$T/out.txt" 2>&1
    RC=$?
  }
  tree() { print -r -- "$(git -C "$W" status --porcelain | tr '\n' ';') $(sha "$W/Stands/oregon_T1/oregon_T1_patch.usdz" | cut -c1-12) $(sha "$W/Stands/oregon_T1/oregon_T1_scene.json" | cut -c1-12)" }
  builds() { cat "$T/state/builds" 2>/dev/null || echo 0 }
  local game deliv t0

  say "truth_shoot self-test (made-up game, made-up build tools; nothing real is built or launched)"
  fresh; game=$(sha "$W/Stands/oregon_T1/oregon_T1_patch.usdz" | cut -c1-12); deliv=$(sha "$T/delivery/engine/oregon_T1_patch.usdz" | cut -c1-12); t0=$(tree)
  run_case; sed 's/^/    | /' "$T/out.txt" | cut -c1-230
  expect "a good run ends 0" $RC 0
  expect "   the worktree is as it was (status, forest file, scene file)" "$(tree)" "$t0"
  expect "   3 builds: the game's forest, then the delivery's (the swap), then the game's again" "$(cut -d' ' -f2 "$T/state/build_log" | tr '\n' ' ')" "$game $deliv $game "
  expect "   3 stills before and 3 with the delivery (the plan has 3)" "$(ls "$T/scratch/shots" | wc -l | tr -d ' ') $(ls "$T/scratch/shots" | grep -c '^base_') $(ls "$T/scratch/shots" | grep -c '^roundx_')" "6 3 3"
  expect "   it says how many stills it made" "$(grep -c 'stills: 3 before + 3 with the delivery of 3 planned' "$T/out.txt")" 1
  expect "   the Simulator is left shut down, with the game-line forest installed" "$(cat "$T/state/sim") $(sha "$T/state/installed.app/oregon_T1/oregon_T1_patch.usdz" | cut -c1-12)" "Shutdown $game"
  expect "   every install happened on a started Simulator" "$(sort -u "$T/state/install_log" | tr '\n' ' ')" "Booted "
  expect "   its build folders and app copies are deleted, the stills and logs kept" "$(ls "$T/scratch" | tr '\n' ' ')" "logs shots "

  fresh; t0=$(tree); run_case FAKE_FAIL_AT=2
  expect "the build fails inside the swap: the script fails" $(( RC != 0 )) 1
  expect "   ... the game's files are back" "$(tree)" "$t0"
  expect "   ... it says so, shoots nothing and starts no Simulator" "$(grep -c 'put back' "$T/out.txt" | sed 's/[1-9][0-9]*/yes/') $(ls "$T/scratch/shots" 2>/dev/null | wc -l | tr -d ' ') $(cat "$T/state/sim")" "yes 0 Shutdown"

  fresh; t0=$(tree)
  env $ENVS FAKE_HANG_AT=2 zsh "$SELF" "$T/delivery" "$T/plan.txt" roundx --worktree "$W" --scratch "$T/scratch" --sim FAKE-SIM-0001 --bundle local.fake.game \
      --stand T1 --stand-folder Stands/oregon_T1 --project Game.xcodeproj --scheme Fake --app-name Fake --driver "$T/driver" \
      --locked "lock/a.swift lock/b.usda" --busy-check off > "$T/out.txt" 2>&1 &
  local pid=$! i
  for (( i = 0; i < 100; i++ )); do [[ -f $T/state/in_swap ]] && break; sleep 0.1; done
  local mid=$(sha "$W/Stands/oregon_T1/oregon_T1_patch.usdz" | cut -c1-12)
  kill -TERM $pid 2>/dev/null; wait $pid; RC=$?
  expect "stopped from outside in the middle of the swap: the delivery's forest was in the worktree at that moment" "$mid" "$deliv"
  expect "   ... the script ends 130" $RC 130
  expect "   ... and the game's files are back" "$(tree)" "$t0"
  sleep 0.5

  fresh; print '{"spots": 2}' > "$T/delivery/engine/oregon_T1_spots.json"; ( cd "$T/delivery/engine" && shasum -a 256 oregon_T1_* > ../SHA256SUMS_T.txt ); t0=$(tree); run_case
  expect "the delivery changes a third file: stopped before any build" "$RC $(builds) $(grep -c 'differ' "$T/out.txt" | sed 's/[1-9][0-9]*/yes/')" "2 0 yes"
  expect "   ... worktree untouched" "$(tree)" "$t0"

  fresh; print "tampered" > "$T/delivery/engine/oregon_T1_patch.usdz"; run_case
  expect "a delivery file does not match its sum: stopped before any build" "$RC $(builds)" "2 0"

  fresh; print "edited" >> "$W/lock/a.swift"; run_case
  expect "the worktree is not clean at the start: stopped before any build" "$RC $(builds)" "2 0"

  fresh; print Booted > "$T/state/sim"; run_case
  expect "the Simulator is already running (someone may be using it): stopped before any build" "$RC $(builds) $(cat "$T/state/sim")" "2 0 Booted"

  fresh; print 'let bid = "local.fake.game"\napp.launchArguments = ["-soundOff", "-stand", "T1"]\nfunc testPlan() {}' > "$T/driver/Drive_w1086.swift"; run_case
  expect "the driver's launch does not carry -silent: stopped before any build" "$RC $(builds)" "2 0"

  fresh; print "L view 1\n# no stills asked" > "$T/plan.txt"; run_case
  expect "a plan that asks for no stills: NOTHING MEASURED, stopped before any build" "$RC $(builds) $(grep -c 'NOTHING MEASURED' "$T/out.txt" | sed 's/[1-9][0-9]*/yes/')" "2 0 yes"

  fresh; t0=$(tree); run_case FAKE_NO_SHOTS=1
  expect "the driver writes no stills: NOTHING MEASURED, not done" "$RC $(grep -c 'NOTHING MEASURED' "$T/out.txt" | sed 's/[1-9][0-9]*/yes/') $(cat "$T/state/sim")" "2 yes Shutdown"
  expect "   ... worktree as it was" "$(tree)" "$t0"

  fresh; run_case --min-free-mb 999999999
  expect "too little disk: stopped with 3 before any build" "$RC $(builds)" "3 0"

  fresh; t0=$(tree); run_case --check-only
  expect "--check-only: every check, no build, no Simulator, ends 0" "$RC $(builds) $(cat "$T/state/sim") $(ls "$T/scratch" 2>/dev/null | wc -l | tr -d ' ')" "0 0 Shutdown 0"

  fresh; env $ENVS zsh "$SELF" "$T/delivery" "$T/plan.txt" > "$T/out.txt" 2>&1; RC=$?
  expect "a wrong call (no tag, no switches): ends 2" $RC 2

  # W1095: run from a linked worktree, the lock named in the print must be the MAIN checkout's lock script. The
  # worktree's own copy works out the game folder from where it lies and so looks at another lock file.
  fresh; local L="$T/linked wt/night"; mkdir -p "$W/.claude/skills/fungi-game-check/scripts"; print "# made-up lock" > "$W/.claude/skills/fungi-game-check/scripts/lock.zsh"
  git -C "$W" add .claude && git -C "$W" -c user.name=selftest -c user.email=selftest@example.invalid commit -q -m "made-up lock script"
  git -C "$W" worktree add -q "$L" HEAD > /dev/null 2>&1; mkdir -p "$L/Game.xcodeproj"
  env $ENVS FAKE_STAND="$L/Stands/oregon_T1" zsh "$SELF" "$T/delivery" "$T/plan.txt" roundx --worktree "$L" --scratch "$T/scratch" --sim FAKE-SIM-0001 --bundle local.fake.game \
      --stand T1 --stand-folder Stands/oregon_T1 --project Game.xcodeproj --scheme Fake --app-name Fake --driver "$T/driver" \
      --locked "lock/a.swift lock/b.usda" --busy-check off --check-only > "$T/out.txt" 2>&1; RC=$?
  expect "run from a linked worktree, --check-only still passes" $RC 0
  expect "   ... its lock line names the main checkout's lock script, not the linked worktree's copy" \
    "$(grep -F 'one-heavy-job lock' "$T/out.txt" | grep -cF "${W:A}/.claude/skills/fungi-game-check/scripts/lock.zsh") $(grep -F 'one-heavy-job lock' "$T/out.txt" | grep -cF "${L:A}/.claude")" "1 0"
  fresh; run_case --check-only
  expect "   ... and run from the main checkout it names that same checkout's lock script (here: MISSING, said so)" \
    "$(grep -F 'one-heavy-job lock' "$T/out.txt" | grep -cF "${W:A}/.claude/skills/fungi-game-check/scripts/lock.zsh") $(grep -F 'one-heavy-job lock' "$T/out.txt" | grep -c 'MISSING')" "1 1"

  rm -rf "$T"
  if (( fails )); then say "SELFTEST truth_shoot: FAIL ($fails wrong)"; return 1; fi
  say "SELFTEST truth_shoot: PASS (15 cases)"; return 0
}

# --------------------------------------------------------------------------------------------- arguments
typeset -A O
KNOWN=(--worktree --scratch --sim --bundle --stand --stand-folder --swap-files --files-dir --sums --project --scheme --app-name --config --driver
       --driver-plan-file --driver-scheme --driver-test --locked --allow-untracked --head --before-tag --min-free-mb --busy-check)
O=(--bundle com.thundergrouse.fungiforage --stand D1S1 --project MushroomGame.xcodeproj --scheme FungiForage --app-name FungiForage --config Debug
   --driver "$HERE/../truth_driver" --driver-plan-file Drive_w1086.swift --driver-scheme W1081Driver --driver-test DrvTests/Drive/testPlan
   --locked "Kit/Sources/Pick/PickV3.swift Kit/Sources/Pick/PickV3Support.swift Kit/Resources/Materials/Baked.usda"
   --allow-untracked "build/" --before-tag base --min-free-mb 50000 --busy-check on)
POS=(); CHECK_ONLY=0; KEEP=0
while (( $# )); do
  case $1 in
    --selftest) selftest; exit $? ;;
    --check-only) CHECK_ONLY=1; shift ;;
    --keep-builds) KEEP=1; shift ;;
    -h|--help) usage; exit 0 ;;
    --*) [[ -n ${KNOWN[(r)$1]} ]] || { say "STOP  unknown switch $1 (see --help)"; exit 2 }
         (( $# >= 2 )) || { say "STOP  $1 needs a value"; exit 2 }
         O[$1]=$2; shift 2 ;;
    *) POS+=("$1"); shift ;;
  esac
done
(( ${#POS} == 3 )) || { say "STOP  wrong call: it needs <delivery folder> <plan file> <tag>"; usage | sed -n '3,6p'; exit 2 }
for k in --worktree --scratch --sim; do [[ -n ${O[$k]} ]] || { say "STOP  wrong call: $k is needed (see --help)"; exit 2 }; done

DELIV=${POS[1]:A}; PLAN=${POS[2]:A}; TAG=${POS[3]}; BEFORE=${O[--before-tag]}
WT=${O[--worktree]:A}; S=${O[--scratch]:A}; SIM=${O[--sim]}; BID=${O[--bundle]}; STAND=${O[--stand]}
STAND_REL=${O[--stand-folder]:-FungiForage/Stands/oregon_$STAND}
FILES=${${O[--files-dir]:-$DELIV/engine}:A}
SWAP=(${=${O[--swap-files]:-oregon_${STAND}_patch.usdz oregon_${STAND}_scene.json}}); FOREST=${SWAP[1]}
LOCKED=(${=O[--locked]}); ALLOW=(${=O[--allow-untracked]})
PROJECT=${O[--project]}; SCHEME=${O[--scheme]}; APPNAME=${O[--app-name]}; CONFIG=${O[--config]}
DRV=${O[--driver]:A}; DRVPLAN=${O[--driver-plan-file]}; DRVSCHEME=${O[--driver-scheme]}; DRVTEST=${O[--driver-test]}; MINFREE=${O[--min-free-mb]}
APPBUILT="$S/dd/Build/Products/$CONFIG-iphonesimulator/$APPNAME.app"
[[ $TAG =~ '^[A-Za-z0-9-]+$' && $BEFORE =~ '^[A-Za-z0-9-]+$' && $TAG != $BEFORE ]] || { say "STOP  wrong call: the tag and the before tag must be plain names (letters, digits, -) and differ"; exit 2 }

renice 10 $$ > /dev/null 2>&1
FAILS=0; CHECKS=0
ok()  { (( CHECKS++ )); say "ok    $*" }
bad() { (( CHECKS++ )); (( FAILS++ )); say "FAIL  $*" }
status_lines() { git -C "$WT" status --porcelain 2>/dev/null | sort }
locked_sums()  { local f; for f in $LOCKED; do print -r -- "$(sha "$WT/$f") $f"; done }
swap_sums()    { local f; for f in $SWAP; do print -r -- "$(sha "$WT/$STAND_REL/$f") $f"; done }
app_sha()      { local f=$(find "$1" -type f -name "$2" 2>/dev/null | head -1); [[ -n $f ]] && sha "$f" }
# The one-heavy-job lock script of the game's MAIN checkout (the folder that holds the worktree's shared .git).
main_lock()    { local c; c=$(git -C "$1" rev-parse --path-format=absolute --git-common-dir 2>/dev/null) && [[ -n $c ]] && print -r -- "${c:A:h}/.claude/skills/fungi-game-check/scripts/lock.zsh" }

# --------------------------------------------------------------------------------------------- 1. checks before anything is written
say "truth_shoot $(date '+%a %d %b %H:%M:%S'): delivery $DELIV"
say "      plan $PLAN | tag $TAG (before stills: $BEFORE) | worktree $WT | scratch $S | Simulator $SIM"
F0=$(free_mb)
if (( F0 < MINFREE )); then say "STOP  disk: $F0 MB free, under $MINFREE"; exit 3; fi
ok "disk: $F0 MB free (stop under $MINFREE)"

[[ -d $DELIV && -d $FILES ]] || { say "STOP  MISSING delivery folder or its files folder: $DELIV, $FILES"; exit 2 }
SUMS=${O[--sums]}
if [[ -z $SUMS ]]; then cand=("$DELIV"/SHA256SUMS*.txt(N)); (( ${#cand} == 1 )) && SUMS=${cand[1]}; fi
[[ -f $SUMS ]] || { say "STOP  MISSING sums file: the delivery folder must hold one SHA256SUMS*.txt, or name it with --sums"; exit 2 }
git -C "$WT" rev-parse --git-dir > /dev/null 2>&1 || { say "STOP  $WT is not a git worktree"; exit 2 }
LOCKSCRIPT=$(main_lock "$WT")
if [[ -n $LOCKSCRIPT ]]; then
  say "note  one-heavy-job lock: this script does not take it. Hold it with the main checkout's lock script$([[ -f $LOCKSCRIPT ]] || print -n ' (MISSING there)'), never a worktree's own copy:"
  say "      one-heavy-job lock line: FGC_WAIT=0 zsh \"$LOCKSCRIPT\" run truth-shoot zsh truth_shoot.zsh ..."
else
  say "note  one-heavy-job lock: the main checkout of $WT could not be worked out; hold the game's lock by hand first"
fi

n=0; nbad=0; DIFF=()
while read -r want name; do
  [[ -z $want || $want == \#* || -z $name ]] && continue
  (( n++ ))
  if [[ $(sha "$FILES/$name") != $want ]]; then (( nbad++ )); say "      sum wrong or file MISSING: $name"; continue; fi
  [[ $(sha "$WT/$STAND_REL/$name") == $want ]] || DIFF+=("$name")
done < "$SUMS"
if (( n == 0 )); then bad "delivery sums: NOTHING MEASURED (the sums file lists no file)"
elif (( nbad )); then bad "delivery sums: $(( n - nbad )) of $n OK, $nbad wrong or missing"
else ok "delivery sums: $n of $n OK"; fi
nout=0; for f in $DIFF; do [[ -n ${SWAP[(r)$f]} ]] || { (( nout++ )); say "      differs from the game but is not a swap file: $f" }; done
if (( ${#DIFF} == 0 )); then bad "delivery against the game: 0 of $n files differ: nothing to check (NOTHING MEASURED)"
elif (( nout )); then bad "delivery against the game: ${#DIFF} of $n files differ, $nout of them outside the swap files (${SWAP})"
else ok "delivery against the game: ${#DIFF} of $n files differ, all swap files (${DIFF})"; fi

HEAD0=$(git -C "$WT" rev-parse HEAD); BR0=$(git -C "$WT" rev-parse --abbrev-ref HEAD)
if [[ -n ${O[--head]} && $HEAD0 != ${O[--head]}* ]]; then bad "worktree HEAD is ${HEAD0[1,9]}, not ${O[--head]}"; else ok "worktree HEAD ${HEAD0[1,9]} on $BR0"; fi
STATUS0=$(status_lines); extra=0
for l in ${(f)STATUS0}; do
  okl=0; for a in $ALLOW; do [[ $l == "?? $a" ]] && okl=1; done
  (( okl )) || { (( extra++ )); say "      git status: $l" }
done
SL=(${(f)STATUS0})
if (( extra )); then bad "worktree is not clean: $extra of ${#SL} lines of git status are beyond what is allowed (${ALLOW})"; else ok "worktree clean: git status has ${#SL} lines, all allowed (${ALLOW})"; fi
git -C "$WT" diff --quiet HEAD 2>/dev/null && ok "worktree: git diff HEAD is empty" || bad "worktree: git diff HEAD is not empty"
LOCK0=$(locked_sums); nl=0; for f in $LOCKED; do [[ -f $WT/$f ]] && (( nl++ )); done
if (( nl == ${#LOCKED} && nl > 0 )); then ok "locked files: $nl of ${#LOCKED} read ($(print -r -- $LOCK0 | tr '\n' ' ' | sed -E 's/([0-9a-f]{12})[0-9a-f]{52} ([^ ]*\/)?([^ /]+)/\3 \1/g'))"; else bad "locked files: $nl of ${#LOCKED} found"; fi
SWAP0=$(swap_sums); nt=0
for f in $SWAP; do git -C "$WT" ls-files --error-unmatch -- "$STAND_REL/$f" > /dev/null 2>&1 && (( nt++ )); done
if (( nt == ${#SWAP} )); then ok "swap files: $nt of ${#SWAP} are in git, so git checkout -- can put them back (forest file now $(sha "$WT/$STAND_REL/$FOREST" | cut -c1-12))"; else bad "swap files: only $nt of ${#SWAP} are in git: git checkout -- could not put them back"; fi
[[ -d $WT/$PROJECT ]] && ok "game project: $PROJECT is there" || bad "game project: MISSING $WT/$PROJECT (make it with xcodegen generate in the worktree first)"

simline=$("$XCRUN" simctl list devices 2>/dev/null | grep -F "$SIM" | head -1)
if [[ -z $simline ]]; then bad "Simulator: no device with id $SIM (a wrong id makes xcodebuild fall back to the Mac)"
elif [[ $simline != *"(Shutdown)"* ]]; then bad "Simulator: it is not shut down (someone may be using it):${simline}"
else ok "Simulator: found and shut down:${simline}"; fi

nd=0; for f in project.yml Host/App.swift UITests/Drive.swift $DRVPLAN; do if [[ -f $DRV/$f ]]; then (( nd += 1 )); else say "      MISSING driver file $DRV/$f"; fi; done
(( nd == 4 )) && ok "driver: 4 of 4 files there ($DRV)" || bad "driver: $nd of 4 files there"
if [[ -f $DRV/$DRVPLAN ]]; then
  nlaunch=$(grep -c 'launchArguments' "$DRV/$DRVPLAN"); nquiet=$(grep 'launchArguments' "$DRV/$DRVPLAN" | grep -F '"-silent"' | grep -cF '"-soundOff"')
  if (( nlaunch > 0 && nquiet == nlaunch )); then ok "driver: $nquiet of $nlaunch launch lines carry -silent and -soundOff"; else bad "driver: only $nquiet of $nlaunch launch lines carry both -silent and -soundOff"; fi
  nstand=$(grep 'launchArguments' "$DRV/$DRVPLAN" | grep -cF "\"-stand\", \"$STAND\"")
  (( nstand == nlaunch && nlaunch > 0 )) && ok "driver: $nstand of $nlaunch launch lines open forest $STAND" || bad "driver: $nstand of $nlaunch launch lines open forest $STAND (the driver's forest is written in its text)"
  grep -qF "\"$BID\"" "$DRV/$DRVPLAN" && ok "driver: it drives $BID" || bad "driver: its text does not name the bundle id $BID"
  grep -q "func ${DRVTEST:t}" "$DRV/$DRVPLAN" && ok "driver: it holds the test ${DRVTEST:t}" || bad "driver: no test ${DRVTEST:t} in $DRVPLAN"
fi
DRVNAME=$(sed -n 's/^name: *//p' "$DRV/project.yml" 2>/dev/null | head -1)
[[ -n $DRVNAME ]] && ok "driver: project name $DRVNAME" || bad "driver: no name in project.yml"

if [[ -f $PLAN ]]; then
  NSHOT=$(awk '$1 == "T" || $1 == "A" || $1 == "S"' "$PLAN" | wc -l | tr -d ' '); NLAUNCH=$(awk '$1 == "L"' "$PLAN" | wc -l | tr -d ' ')
  NDUP=$(awk '$1 == "T" || $1 == "A" || $1 == "S" {print $2}' "$PLAN" | sort | uniq -d | wc -l | tr -d ' ')
  if (( NSHOT == 0 )); then bad "plan: it asks for 0 stills: NOTHING MEASURED"
  elif (( NDUP )); then bad "plan: $NDUP still names are used twice (one would overwrite the other)"
  elif (( NLAUNCH == 0 )); then bad "plan: no launch line (L ...) before its $NSHOT stills"
  else ok "plan: $NSHOT stills in $NLAUNCH launches"; fi
else NSHOT=0; bad "plan: MISSING $PLAN"; fi

if [[ ${O[--busy-check]} != off ]]; then
  other=$(pgrep -lf '(^|/)xcodebuild( |$)' | grep -v -- '-runFirstLaunch' | head -1)
  [[ -z $other ]] && ok "no other xcodebuild is running" || bad "another heavy job is running: $other"
fi
nold=0; for d in dd drvdd apps driver; do [[ -e $S/$d ]] && { (( nold++ )); say "      already there: $S/$d" }; done
olds=("$S/shots/${BEFORE}_"*.png(N) "$S/shots/${TAG}_"*.png(N))
if (( nold || ${#olds} )); then bad "scratch folder: $nold old build folders and ${#olds} old stills with these tags are in the way (it never overwrites or deletes what it did not make)"; else ok "scratch folder: nothing in the way"; fi

say "CHECK before the first build: $CHECKS things checked, $FAILS failed"
if (( FAILS )); then say "STOP  nothing was built, launched or changed"; exit 2; fi
if (( CHECK_ONLY )); then say "DONE  --check-only: nothing was built, launched or changed"; exit 0; fi

# --------------------------------------------------------------------------------------------- the safety net
SWAPPED=0; BOOTED=0; BUILD_PID=; SWAP_START=0; SWAP_END=0
put_back() {     # the game's own files back into the worktree
  local rel=() f rc; for f in $SWAP; do rel+=("$STAND_REL/$f"); done
  git -C "$WT" checkout -- $rel; rc=$?
  SWAP_END=$(date +%s); SWAPPED=0
  if (( rc )); then say "FAIL  PUT-BACK FAILED (git checkout ended $rc). The worktree may still hold the delivery's files. Run by hand: git -C \"$WT\" checkout -- $rel"; return 1; fi
  say "ok    put back: git checkout -- ${#rel} files; the swap lasted $(( SWAP_END - SWAP_START )) s"
}
finish() {
  [[ -n $BUILD_PID ]] && { kill $BUILD_PID 2>/dev/null; BUILD_PID= }
  (( SWAPPED )) && { say "note  stopped inside the swap: putting the game's files back"; put_back }
  (( BOOTED )) && { "$XCRUN" simctl shutdown "$SIM" > /dev/null 2>&1; BOOTED=0; say "note  Simulator shut down" }
}
trap 'finish' EXIT                       # top level on purpose: in zsh an EXIT trap set in a function fires when the function returns
trap 'finish; exit 130' INT TERM HUP

build_game() {   # build_game <log name>: the game for the Simulator, into the scratch folder
  local f=$(free_mb) rc
  (( f >= MINFREE )) || { say "STOP  disk: $f MB free, under $MINFREE, before build $1"; return 3 }
  ( cd "$WT" && exec "$XCODEBUILD" build -project "$PROJECT" -scheme "$SCHEME" -configuration "$CONFIG" -destination "id=$SIM" -derivedDataPath "$S/dd" ) > "$S/logs/build_$1.log" 2>&1 &
  BUILD_PID=$!; wait $BUILD_PID; rc=$?; BUILD_PID=
  return $rc
}
tree_check() {   # tree_check <when>: the worktree is as it was at the start
  local b=0
  [[ $(git -C "$WT" rev-parse HEAD) == $HEAD0 ]] || { (( b++ )); say "      HEAD moved" }
  [[ $(status_lines) == $STATUS0 ]] || { (( b++ )); say "      git status changed: $(status_lines | tr '\n' ';')" }
  git -C "$WT" diff --quiet HEAD || { (( b++ )); say "      git diff HEAD is not empty" }
  [[ $(locked_sums) == $LOCK0 ]] || { (( b++ )); say "      a locked file changed" }
  [[ $(swap_sums) == $SWAP0 ]] || { (( b++ )); say "      a forest file is not the game's" }
  if (( b )); then say "FAIL  worktree $1: 5 things checked (HEAD, git status, git diff, ${#LOCKED} locked files, ${#SWAP} forest files), $b changed"; return 1; fi
  say "ok    worktree $1: 5 things checked (HEAD ${HEAD0[1,9]}, git status, git diff, ${#LOCKED} locked files, ${#SWAP} forest files), 0 changed"
}
die() { say "STOP  $1"; exit ${2:-1} }

mkdir -p "$S/logs" "$S/shots" "$S/apps" || die "cannot make the scratch folders" 2
MADE=("$S/dd" "$S/apps" "$S/drvdd" "$S/driver")       # this run's own folders (the checks above proved none was there)
tidy() { (( KEEP )) && return; local d; for d in $MADE; do [[ -n $S && -d $d ]] && rm -rf "$d"; done; say "ok    deleted this run's build folders and app copies (stills and logs kept in $S)" }

# --------------------------------------------------------------------------------------------- 2. the game as it is
T0=$(date +%s); build_game base; rc=$?
(( rc == 0 )) || { tidy; die "the build of the game as it is ended $rc (log $S/logs/build_base.log)" $(( rc == 3 ? 3 : 1 )) }
cp -R "$APPBUILT" "$S/apps/base.app" || { tidy; die "cannot keep a copy of the app" }
BASE_SHA=$(app_sha "$S/apps/base.app" "$FOREST"); WANT_BASE=$(sha "$WT/$STAND_REL/$FOREST")
[[ -n $BASE_SHA && $BASE_SHA == $WANT_BASE ]] || { tidy; die "the app copy 'before' does not hold the game's forest file (${BASE_SHA[1,12]} against ${WANT_BASE[1,12]})" }
say "ok    built the game as it is in $(( $(date +%s) - T0 )) s; app copy 'before' holds forest file ${BASE_SHA[1,12]} (1 file checked)"

# --------------------------------------------------------------------------------------------- 3. swap, build, put back: ONE step
swap_build() {
  local f rc
  SWAP_START=$(date +%s); SWAPPED=1
  for f in $DIFF; do cp "$FILES/$f" "$WT/$STAND_REL/$f" || { put_back; return 4 }; done
  build_game after; rc=$?
  put_back || return 5
  return $rc
}
swap_build; rc=$?
tree_check "after the put-back" || { tidy; die "THE WORKTREE IS NOT AS IT WAS. Look at it before anything else." }
(( rc == 0 )) || { tidy; die "the build with the delivery's files ended $rc (log $S/logs/build_after.log); the game's files were put back" $(( rc == 3 ? 3 : 1 )) }
cp -R "$APPBUILT" "$S/apps/after.app" || { tidy; die "cannot keep a copy of the app" }
AFTER_SHA=$(app_sha "$S/apps/after.app" "$FOREST"); WANT_AFTER=$(sha "$FILES/$FOREST")
[[ -n $AFTER_SHA && $AFTER_SHA == $WANT_AFTER ]] || { tidy; die "the app copy 'with the delivery' does not hold the delivery's forest file (${AFTER_SHA[1,12]} against ${WANT_AFTER[1,12]})" }
say "ok    app copy 'with the delivery' holds forest file ${AFTER_SHA[1,12]} = the delivery's (1 file checked)"

# --------------------------------------------------------------------------------------------- 4. once more from the restored tree
build_game restored; rc=$?
(( rc == 0 )) || { tidy; die "the last build from the restored tree ended $rc (log $S/logs/build_restored.log)" $(( rc == 3 ? 3 : 1 )) }
nsame=0; for f in $SWAP; do [[ -n $(app_sha "$APPBUILT" "$f") && $(app_sha "$APPBUILT" "$f") == $(app_sha "$S/apps/base.app" "$f") ]] && (( nsame++ )); done
(( nsame == ${#SWAP} )) || { tidy; die "the last build from the restored tree does not hold the game's forest files ($nsame of ${#SWAP} the same)" }
say "ok    the last build from the restored tree holds the game's forest files again ($nsame of ${#SWAP} the same as 'before')"
tree_check "after the three builds" || { tidy; die "THE WORKTREE IS NOT AS IT WAS. Look at it before anything else." }

# --------------------------------------------------------------------------------------------- 5. the driver and the stills
mkdir -p "$S/driver/UITests" && cp "$DRV/project.yml" "$S/driver/" && cp -R "$DRV/Host" "$S/driver/" && cp "$DRV/$DRVPLAN" "$S/driver/UITests/Drive.swift" || { tidy; die "cannot lay out the driver in the scratch folder" }
( cd "$S/driver" && "$XCODEGEN" generate -q ) > "$S/logs/driver_gen.log" 2>&1 || { tidy; die "xcodegen could not make the driver project (log $S/logs/driver_gen.log)" }
"$XCODEBUILD" build-for-testing -project "$S/driver/$DRVNAME.xcodeproj" -scheme "$DRVSCHEME" -destination "id=$SIM" -derivedDataPath "$S/drvdd" > "$S/logs/driver_build.log" 2>&1 \
  || { tidy; die "the driver did not build (log $S/logs/driver_build.log)" }
say "ok    driver built (the plan-reading file laid in as UITests/Drive.swift, as W1086 did)"

"$XCRUN" simctl boot "$SIM" > /dev/null 2>&1; BOOTED=1
"$XCRUN" simctl bootstatus "$SIM" -b > /dev/null 2>&1
shoot() {        # shoot <app copy> <tag>: install, run the plan, count the stills
  local -a n
  "$XCRUN" simctl terminate "$SIM" "$BID" > /dev/null 2>&1
  "$XCRUN" simctl install "$SIM" "$1" || { say "FAIL  could not install $1"; return 1 }
  # the three TEST_RUNNER_ values must be in xcodebuild's own environment (game-check lesson W132)
  TEST_RUNNER_DRV_OUT="$S/shots" TEST_RUNNER_DRV_TAG="$2" TEST_RUNNER_DRV_PLAN="$PLAN" "$XCODEBUILD" test-without-building -project "$S/driver/$DRVNAME.xcodeproj" \
    -scheme "$DRVSCHEME" -destination "id=$SIM" -derivedDataPath "$S/drvdd" -only-testing:"$DRVTEST" > "$S/logs/shoot_$2.log" 2>&1
  say "      $2: driver ended $? at $(date +%T)"
  grep 'DRV|' "$S/logs/shoot_$2.log" | grep -v '^ *t =' | sed 's/.*DRV|/DRV|/' | cut -c1-330 > "$S/logs/driver_$2.txt"
  n=("$S/shots/${2}_"*.png(N))
  say "      $2: ${#n} stills of $NSHOT planned; driver lines in $S/logs/driver_$2.txt"
}
shoot "$S/apps/base.app" "$BEFORE"
shoot "$S/apps/after.app" "$TAG"

# --------------------------------------------------------------------------------------------- 6. leave it as found
"$XCRUN" simctl terminate "$SIM" "$BID" > /dev/null 2>&1
"$XCRUN" simctl install "$SIM" "$S/apps/base.app"
INST=$("$XCRUN" simctl get_app_container "$SIM" "$BID" app 2> /dev/null); INST_SHA=$(app_sha "$INST" "$FOREST")
LEFT=0
[[ -n $INST_SHA && $INST_SHA == $BASE_SHA ]] && say "ok    Simulator left with the game-line build (forest file read back ${INST_SHA[1,12]}, 1 file checked)" \
  || { LEFT=1; say "FAIL  the Simulator's installed game does not hold the game-line forest file (${INST_SHA[1,12]} against ${BASE_SHA[1,12]})" }
"$XCRUN" simctl shutdown "$SIM" > /dev/null 2>&1; BOOTED=0
say "ok    Simulator shut down"
tidy
tree_check "at the end" || LEFT=1
NB=("$S/shots/${BEFORE}_"*.png(N)); NA=("$S/shots/${TAG}_"*.png(N))
say "stills: ${#NB} before + ${#NA} with the delivery of $NSHOT planned each, in $S/shots (disk $(free_mb) MB free)"
if (( ${#NB} == 0 || ${#NA} == 0 )); then say "truth_shoot: NOTHING MEASURED (a side has no stills)"; exit 2; fi
if (( LEFT || ${#NB} != NSHOT || ${#NA} != NSHOT )); then say "truth_shoot: FAIL (stills missing, or something was not left as found: read the lines above)"; exit 1; fi
say "truth_shoot: DONE. Next, for each view: python3 \"$HERE/truth_check.py\" \"$S/shots/${BEFORE}_<view>.png\" \"$S/shots/${TAG}_<view>.png\" <still before> <still after> --boxes <boxes.json> --view <view>"
exit 0
