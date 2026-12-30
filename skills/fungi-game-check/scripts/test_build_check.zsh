#!/bin/zsh
# W205 test for build_check.zsh (the phone-build check). Builds nothing and launches nothing.
#   zsh test_build_check.zsh [path/to/FungiV5.app] [path/to/FungiForage.app]   (W135: the second app, or FORAGE_APP)
# Default app: build/w205/Build/Products/Debug-iphonesimulator/FungiV5.app (build it once under the Xcode lane lock).
# Each case clones the .app (APFS copy-on-write, cp -c, no extra disk) into build/w205-check-tmp/, breaks it, runs the check.
setopt pipefail
HERE=${0:A:h}
REPO=${HERE:h:h:h:h}
CHECK=$HERE/build_check.zsh
ENGINE=$REPO/EngineLab/Resources/Engine
APP=${1:-$REPO/build/w205/Build/Products/Debug-iphonesimulator/FungiV5.app}
TMP=$REPO/build/w205-check-tmp
fails=0
# W135: FGC_ONLY=friends runs every case but the Fungi Forage app's; FGC_ONLY=forage only the forage rule's cases
ONLY=${FGC_ONLY:-all}
pass() { print "PASS  $1" }
fail() { print "FAIL  $1"; (( fails++ )) }

[[ -d $APP ]] || { print "FAIL  no Simulator build at $APP (build it first under the Xcode lane lock)"; exit 2 }

# 0. the check script exists, and never launches or installs anything
if [[ -f $CHECK ]]; then pass "check script exists: ${CHECK#$REPO/}"
else fail "check script missing: ${CHECK#$REPO/}"; fi
if [[ -f $CHECK ]] && grep -Eq 'simctl|devicectl|ios-deploy|xcodebuild' $CHECK; then
  fail "check script mentions simctl/devicectl/ios-deploy/xcodebuild (it must never build, install or launch)"
else pass "check script never installs, launches or builds"; fi

if [[ $ONLY != forage ]]; then
# 0b. sha256 lists cover cottage, both tables and Alder creek (generated from the current source art)
for f in cottage/cottage_scene.json cottage/cottage_patch.usdz \
         oregon_table/oregon_table_v2_scene.json oregon_table/oregon_table_v2.usdz \
         nordmarka_table/nordmarka_table_scene.json nordmarka_table/nordmarka_table.usdz \
         alder_creek/alder_creek_scene.json alder_creek/alder_creek_patch_v2.usdz alder_creek/alder_creek_bark_bare.png; do
  want=$(shasum -a 256 "$ENGINE/$f" | cut -d' ' -f1)
  if grep -hq "^$want  $f\$" $ENGINE/*.sha256(N) /dev/null; then pass "sha256 list has $f"   # no pipe: grep -q + pipefail failed on cat SIGPIPE
  else fail "no sha256 list line '<sha>  $f' in EngineLab/Resources/Engine/*.sha256"; fi
done

fi
fresh() { # fresh <case> -> clones the app, prints the clone path
  rm -rf "$TMP/$1"; mkdir -p "$TMP/$1"
  cp -Rc "$APP" "$TMP/$1/" || cp -R "$APP" "$TMP/$1/"
  print "$TMP/$1/${APP:t}"
}
flipbyte() { /usr/bin/python3 -I -c 'import sys
p=sys.argv[1]
with open(p,"r+b") as f:
    f.seek(-1,2); b=f.read(1); f.seek(-1,2); f.write(bytes([b[0]^1]))' "$1" }
run_check() { # run_check <app> -> sets OUT and RC
  if [[ -f $CHECK ]]; then OUT=$(zsh "$CHECK" "$1" 2>&1); RC=$?; else OUT="(no check script)"; RC=127; fi
}

if [[ $ONLY != forage ]]; then
# 1. good copy -> exit 0, places listed, build kind and size printed
app=$(fresh good); run_check $app
if (( RC == 0 )); then pass "good copy exits 0"; else fail "good copy exit $RC, want 0"; print -r -- "$OUT" | tail -5 | sed 's/^/      /'; fi
print -r -- "$OUT" | grep -q 'Simulator' && pass "prints kind Simulator" || fail "good copy: build kind 'Simulator' not printed"
print -r -- "$OUT" | grep -q 'Debug' && pass "prints config Debug" || fail "good copy: build config 'Debug' not printed"
print -r -- "$OUT" | grep -Eiq '[0-9.]+ ?(KB|MB|GB)' && pass "prints app size" || fail "good copy: app size (e.g. '5.4 GB') not printed"
for place in alder_creek cottage yard grad_lab oregon_table nordmarka_table oregon_D1S1 oregon_D9S3; do
  print -r -- "$OUT" | grep -q "$place" && pass "lists place $place" || fail "good copy: place '$place' not listed"
done

# 2..n. one art file deleted or changed by one byte -> non-zero, and the file is named
bad_case() { # bad_case <name> <delete|flip> <file in the app>
  local app=$(fresh $1)
  [[ -f $app/$3 ]] || { fail "$1: test setup, $3 not in the app"; return }
  if [[ $2 == delete ]]; then rm -f "$app/$3"; else flipbyte "$app/$3"; fi
  run_check $app
  if (( RC != 0 && RC != 127 )); then pass "$1: exits non-zero ($RC)"
  else fail "$1: $2 $3 -> exit $RC, want non-zero from the check"; fi
  print -r -- "$OUT" | grep -q "${3:t}" && pass "$1: names ${3:t}" || fail "$1: output does not name ${3:t}"
}
bad_case cottage-deleted   delete cottage_scene.json
bad_case cottage-usdz-del  delete cottage_patch.usdz
bad_case alder-changed     flip   alder_creek_scene.json
bad_case alder-png-changed flip   alder_creek_bark_bare.png
bad_case table-changed     flip   oregon_table_v2_scene.json
bad_case nordtable-deleted delete nordmarka_table.usdz
bad_case stand-deleted     delete oregon_D1S1_scene.json
bad_case yard-changed      flip   yard_scene.json

# W161: nothing of Fungi Forage in Fungi Forage: a Fungi Forage app carrying a Fieldbook portrait fails and names it
app=$(fresh friends-portrait)
mkdir -p "$app/Portraits" && cp "$REPO/FungiForage/Resources/Portraits/deceiver.png" "$app/Portraits/" 2>/dev/null \
  || print "      (setup: no FungiForage/Resources/Portraits/deceiver.png in the repo)"
run_check $app
if (( RC != 0 && RC != 127 )) && print -r -- "$OUT" | grep -q 'deceiver.png'; then pass "friends-portrait: a Fieldbook portrait in Fungi Forage fails and is named"
else fail "friends-portrait: Fungi Forage with Portraits/deceiver.png -> exit $RC, want non-zero naming deceiver.png"; fi

# W207 (V103): a Beta build carries only the three showcase pins' stands (D1, D5, D8). project.yml leaves the other 18
# Oregon stands' art out of the Beta build on purpose, so the check counts it as not shipped (never missing), lists
# only the nine stands and passes; a showcase stand's art gone from a Beta build still fails.
# W144: the clone is a Debug app (Simulator or phone) renamed Beta, so it also drops everything else project.yml's Beta
# config leaves out (fern_try, the r7try patch): a Debug app carries them and a real Beta app does not.
BETA_OUT=(${(z)$(awk '/^  [^ ]/{t=($1=="FungiV5:")} t&&/^        [A-Za-z]+:[ ]*$/{b=($1=="Beta:")}
  t&&b&&/EXCLUDED_SOURCE_FILE_NAMES:/{sub(/^[^:]*:[ ]*"?/,""); sub(/".*/,""); print}' $REPO/project.yml)})
beta_app() { # beta_app <case> -> a clone inside a Beta-iphonesimulator folder (the check reads the config from the path)
  rm -rf "$TMP/$1"; mkdir -p "$TMP/$1/Beta-iphonesimulator"
  cp -Rc "$APP" "$TMP/$1/Beta-iphonesimulator/" || cp -R "$APP" "$TMP/$1/Beta-iphonesimulator/"
  local g; for g in $BETA_OUT; do rm -rf "$TMP/$1/Beta-iphonesimulator/${APP:t}"/${~g}(N); done
  print "$TMP/$1/Beta-iphonesimulator/${APP:t}"
}
(( ${#BETA_OUT} )) || fail "beta: test setup, no Beta EXCLUDED_SOURCE_FILE_NAMES read from project.yml"
app=$(beta_app beta-nine)
for d in 2 3 4 6 7 9; do for s in 1 2 3; do rm -f "$app"/oregon_D${d}S${s}_*(N); done; done
run_check $app
# W144: a Debug clone is not a real Beta app's size, so the 4.0 GB rule alone (its only FAIL) is a note here, not this case
others=$(print -r -- "$OUT" | grep '^FAIL' | grep -v '^FAIL  base app')
if (( RC == 0 )); then pass "beta-nine: Beta build without the 18 other stands exits 0"
elif (( RC == 1 )) && [[ -z $others ]] && print -r -- "$OUT" | grep -q '^RESULT: FAIL (base app'; then
  pass "beta-nine: Beta build without the 18 other stands fails only the size rule"
  print "NOTE  beta-nine: $(print -r -- "$OUT" | grep '^base app') on this Debug clone (the 4.0 GB rule, not this case)"
else fail "beta-nine: exit $RC, want 0 (the 18 stands are left out of Beta on purpose)"; print -r -- "$OUT" | grep -E '^(FAIL|art|RESULT)' | sed 's/^/      /'; fi
print -r -- "$OUT" | grep -q 'config: Beta' && pass "beta-nine: prints config Beta" || fail "beta-nine: config 'Beta' not printed"
placesline=$(print -r -- "$OUT" | grep '^places')
for st in D1S1 D1S2 D1S3 D5S1 D5S2 D5S3 D8S1 D8S2 D8S3; do
  [[ $placesline == *oregon_$st* ]] && pass "beta-nine: lists oregon_$st" || fail "beta-nine: oregon_$st not listed"
done
if [[ $placesline == *oregon_D2S1* || $placesline == *oregon_D9S3* ]]; then fail "beta-nine: lists a left-out stand"
else pass "beta-nine: lists no left-out stand"; fi
print -r -- "$OUT" | grep -q 'missing  oregon_D2S1' && fail "beta-nine: a left-out stand counted as missing" || pass "beta-nine: left-out stands not counted as missing"
app=$(beta_app beta-showcase-gone)
for d in 2 3 4 6 7 9; do for s in 1 2 3; do rm -f "$app"/oregon_D${d}S${s}_*(N); done; done
rm -f "$app/oregon_D5S1_scene.json"
run_check $app
if (( RC != 0 && RC != 127 )); then pass "beta-showcase-gone: exits non-zero ($RC)"
else fail "beta-showcase-gone: a showcase stand's scene gone -> exit $RC, want non-zero"; fi
print -r -- "$OUT" | grep -q 'oregon_D5S1_scene.json' && pass "beta-showcase-gone: names oregon_D5S1_scene.json" || fail "beta-showcase-gone: output does not name oregon_D5S1_scene.json"

fi
# W135: the forage rule. `--forage` applies it whatever the bundle id: Fungi Forage' app fails on the id, the name
# and the places. A Fungi Forage app (second argument, or FORAGE_APP) passes with exactly its six places.
app=$(fresh forage-on-friends)
if [[ -f $CHECK ]]; then OUT=$(zsh "$CHECK" --forage "$app" 2>&1); RC=$?; else OUT="(no check script)"; RC=127; fi
if (( RC == 1 )); then pass "forage-on-friends: --forage on Fungi Forage exits 1"
else fail "forage-on-friends: --forage on Fungi Forage exit $RC, want 1"; print -r -- "$OUT" | tail -3 | sed 's/^/      /'; fi
for what in "forage: bundle id" "forage: name" "forage: places"; do
  print -r -- "$OUT" | grep -q "^FAIL  $what" && pass "forage-on-friends: fails on ${what#forage: }" || fail "forage-on-friends: no 'FAIL  $what' line"
done
if [[ $ONLY != friends ]]; then
FAPP=${2:-${FORAGE_APP:-$REPO/build/w135/Build/Products/Debug-iphonesimulator/FungiForage.app}}
if [[ -d $FAPP ]]; then
  OUT=$(zsh "$CHECK" "$FAPP" 2>&1); RC=$?
  if (( RC == 0 )); then pass "forage-good: Fungi Forage app exits 0 (rule chosen by its bundle id)"
  else fail "forage-good: exit $RC, want 0"; print -r -- "$OUT" | grep -E '^(FAIL|RESULT)' | sed 's/^/      /'; fi
  print -r -- "$OUT" | grep -q '^forage: places ok: cottage oregon_D1S1 oregon_D1S2 oregon_D1S3 oregon_D5S2 oregon_table_v2$' \
    && pass "forage-good: exactly the six places" || fail "forage-good: places line not the six"
  # W161: the ten Fieldbook portraits are Fungi Forage art, byte for byte against FungiForage/Resources/Portraits
  print -r -- "$OUT" | grep -q '^forage portraits: 10 match, 0 missing, 0 changed' \
    && pass "forage-good: the ten portraits match" || fail "forage-good: no 'forage portraits: 10 match, 0 missing, 0 changed' line"
  for c in delete flip; do
    rm -rf "$TMP/forage-portrait-$c"; mkdir -p "$TMP/forage-portrait-$c"
    cp -Rc "$FAPP" "$TMP/forage-portrait-$c/" || cp -R "$FAPP" "$TMP/forage-portrait-$c/"
    app="$TMP/forage-portrait-$c/${FAPP:t}"
    if [[ ! -f $app/Portraits/blue_knight.png ]]; then fail "forage-portrait-$c: test setup, Portraits/blue_knight.png not in the Fungi Forage app"; continue; fi
    if [[ $c == delete ]]; then rm -f "$app/Portraits/blue_knight.png"; else flipbyte "$app/Portraits/blue_knight.png"; fi
    OUT=$(zsh "$CHECK" "$app" 2>&1); RC=$?
    if (( RC == 1 )) && print -r -- "$OUT" | grep -q 'blue_knight.png'; then pass "forage-portrait-$c: a portrait ${c}d fails and is named"
    else fail "forage-portrait-$c: exit $RC or blue_knight.png not named"; fi
  done
  rm -rf "$TMP/forage-changed"; mkdir -p "$TMP/forage-changed"
  cp -Rc "$FAPP" "$TMP/forage-changed/" || cp -R "$FAPP" "$TMP/forage-changed/"
  app="$TMP/forage-changed/${FAPP:t}"
  flipbyte "$app/oregon_D5S2/oregon_D5S2_spots.json"
  OUT=$(zsh "$CHECK" "$app" 2>&1); RC=$?
  if (( RC == 1 )) && print -r -- "$OUT" | grep -q 'oregon_D5S2_spots.json'; then pass "forage-changed: a changed stand file fails and is named"
  else fail "forage-changed: exit $RC or oregon_D5S2_spots.json not named"; fi
  # W404: a scene file named by a ForayKinds row's `from` (the blue knight's oregon_D4S2, loose at the app root) is a guest
  # file, not a place: the places rule passes and prints it on its own line. A stand nobody's row names still FAILs.
  rm -rf "$TMP/forage-guest"; mkdir -p "$TMP/forage-guest"
  cp -Rc "$FAPP" "$TMP/forage-guest/" || cp -R "$FAPP" "$TMP/forage-guest/"
  app="$TMP/forage-guest/${FAPP:t}"
  [[ -f $app/oregon_D4S2_scene.json ]] || cp "$REPO/FungiV5/Resources/fern_try/oregon_D4S2/oregon_D4S2_scene.json" "$app/"
  OUT=$(zsh "$CHECK" "$app" 2>&1); RC=$?
  if (( RC == 0 )); then pass "forage-guest: Fungi Forage with the blue knight's guest scene file exits 0"
  else fail "forage-guest: exit $RC, want 0 (oregon_D4S2 is a guest file, not a place)"; print -r -- "$OUT" | grep -E '^(FAIL|RESULT)' | sed 's/^/      /'; fi
  print -r -- "$OUT" | grep -q '^forage: places ok: cottage oregon_D1S1 oregon_D1S2 oregon_D1S3 oregon_D5S2 oregon_table_v2$' \
    && pass "forage-guest: places are still the six" || fail "forage-guest: places line not the six"
  print -r -- "$OUT" | grep -Eq '^guest files: .*oregon_D4S2 \(blue knight\)' \
    && pass "forage-guest: prints 'guest files: oregon_D4S2 (blue knight)'" || fail "forage-guest: no 'guest files: oregon_D4S2 (blue knight)' line"
  for c in loose folder; do
    rm -rf "$TMP/forage-extra-$c"; mkdir -p "$TMP/forage-extra-$c"
    cp -Rc "$FAPP" "$TMP/forage-extra-$c/" || cp -R "$FAPP" "$TMP/forage-extra-$c/"
    app="$TMP/forage-extra-$c/${FAPP:t}"
    if [[ $c == loose ]]; then cp "$app/oregon_D5S2/oregon_D5S2_scene.json" "$app/oregon_D9S3_scene.json"; extra=oregon_D9S3
    else mkdir -p "$app/oregon_D2S1"; cp "$app/oregon_D5S2/oregon_D5S2_scene.json" "$app/oregon_D2S1/oregon_D2S1_scene.json"; extra=oregon_D2S1; fi
    OUT=$(zsh "$CHECK" "$app" 2>&1); RC=$?
    if (( RC == 1 )) && print -r -- "$OUT" | grep -q "^FAIL  forage: places differ: .*$extra"; then
      pass "forage-extra-$c: a stand no ForayKinds row names ($extra) still fails the places rule"
    else fail "forage-extra-$c: $extra in the app -> exit $RC, want 1 with 'FAIL  forage: places differ' naming it"; fi
    print -r -- "$OUT" | grep -E '^guest files:' | grep -q "$extra" && fail "forage-extra-$c: $extra listed as a guest file" \
      || pass "forage-extra-$c: $extra not called a guest file"
  done
else
  fail "forage-good: no Fungi Forage app at $FAPP (build it first)"
fi
fi

# W159 (V200 point 1, V202 "pick one" = try 4): each app carries its own icon.
# The check reads the app's icon PNGs named in Info.plist (CFBundleIcons, loose at the top level, e.g. AppIcon60x60@2x.png
# and AppIcon76x76@2x~ipad.png), takes the largest, scales the app's own source down to that size and compares pixels.
# Fungi Forage's source = try 4 copied byte for byte; Fungi Forage' source = its own AppIcon-1024.png (unchanged).
# Contract: a good app prints a line starting 'icon: ok'; a wrong icon prints a line starting 'FAIL  icon' and exits 1.
TRY4_SHA=927b469c731e94f7c52201c8748bbb40cad75c23e5646385f83aaeea7d87653e      # board sheets/W147/try4.png
FRIENDS_ICON_SHA=c1245beff4c1a7ea667bcf2076b89e6b1055bd6b1a3c76121f6aa3f0f3fe88a8
FORAGE_ICON_SRC=$REPO/FungiForage/Resources/ForageAssets.xcassets/AppIcon.appiconset/AppIcon-1024.png
FRIENDS_ICON_SRC=$REPO/FungiV5/Resources/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png
sha_of() { [[ -f $1 ]] && shasum -a 256 "$1" | cut -d' ' -f1 }
icon_files() { # icon_files <app> -> the loose top-level icon PNGs (AppIcon*.png)
  print -l -- "$1"/AppIcon*.png(N)
}
paint_icons() { # paint_icons <app> <1024 source png> -> every loose icon PNG redrawn from the source at its own size
  local f w h
  for f in ${(f)"$(icon_files "$1")"}; do
    w=$(sips -g pixelWidth "$f" | awk '/pixelWidth/{print $2}'); h=$(sips -g pixelHeight "$f" | awk '/pixelHeight/{print $2}')
    sips -s format png -z $h $w "$2" --out "$f" >/dev/null
  done
}
if [[ $(sha_of $FORAGE_ICON_SRC) == $TRY4_SHA ]]; then pass "icon-source: Fungi Forage's icon source is try 4 byte for byte"
else fail "icon-source: ${FORAGE_ICON_SRC#$REPO/} missing or not try 4 byte for byte (want sha256 $TRY4_SHA)"; fi
if [[ $(sha_of $FRIENDS_ICON_SRC) == $FRIENDS_ICON_SHA ]]; then pass "icon-source: Fungi Forage' icon source unchanged"
else fail "icon-source: ${FRIENDS_ICON_SRC#$REPO/} changed (Fungi Forage keeps its icon)"; fi
if [[ $ONLY != forage ]]; then
  app=$(fresh friends-icon); run_check $app
  print -r -- "$OUT" | grep -q '^icon: ok' && pass "friends-icon: Fungi Forage' icon checked against its own source" \
    || fail "friends-icon: no 'icon: ok' line for Fungi Forage"
  app=$(fresh friends-try4)
  if [[ -f "/Users/you/YOUR-FOLDER/Mushroom-Game/handoff/v5/board/sheets/W147/try4.png" ]]; then
    src4="/Users/you/YOUR-FOLDER/Mushroom-Game/handoff/v5/board/sheets/W147/try4.png"
  else src4=$FORAGE_ICON_SRC; fi
  if [[ -f $src4 && -n $(icon_files $app) ]]; then
    paint_icons $app "$src4"; run_check $app
    if (( RC == 1 )) && print -r -- "$OUT" | grep -q '^FAIL  icon'; then pass "friends-try4: Fungi Forage carrying try 4 fails on the icon"
    else fail "friends-try4: Fungi Forage carrying try 4 -> exit $RC, want 1 with a 'FAIL  icon' line"; fi
  else fail "friends-try4: test setup, no try 4 picture or no icon PNGs in the app"; fi
fi
if [[ $ONLY != friends ]]; then
  FAPP=${2:-${FORAGE_APP:-$REPO/build/w135/Build/Products/Debug-iphonesimulator/FungiForage.app}}
  if [[ -d $FAPP ]]; then
    OUT=$(zsh "$CHECK" "$FAPP" 2>&1); RC=$?
    print -r -- "$OUT" | grep -q '^icon: ok' && pass "forage-icon: Fungi Forage's icon is try 4" \
      || { fail "forage-icon: no 'icon: ok' line for Fungi Forage (its icon is not try 4)"; print -r -- "$OUT" | grep -E '^(FAIL  icon|icon|RESULT)' | sed 's/^/      /'; }
    # the red case: a Fungi Forage app carrying Fungi Forage' icon (its icon PNGs and Assets.car) fails
    rm -rf "$TMP/forage-friends-icon"; mkdir -p "$TMP/forage-friends-icon"
    cp -Rc "$FAPP" "$TMP/forage-friends-icon/" || cp -R "$FAPP" "$TMP/forage-friends-icon/"
    app="$TMP/forage-friends-icon/${FAPP:t}"
    for f in ${(f)"$(icon_files $app)"}; do rm -f "$f"; done
    for f in ${(f)"$(icon_files $APP)"}; do cp "$f" "$app/"; done
    [[ -f $APP/Assets.car ]] && cp "$APP/Assets.car" "$app/Assets.car"
    OUT=$(zsh "$CHECK" "$app" 2>&1); RC=$?
    if (( RC == 1 )) && print -r -- "$OUT" | grep -q '^FAIL  icon'; then pass "forage-friends-icon: Fungi Forage carrying Fungi Forage' icon fails on the icon"
    else fail "forage-friends-icon: Fungi Forage carrying Fungi Forage' icon -> exit $RC, want 1 with a 'FAIL  icon' line"; fi
  else
    fail "forage-icon: no Fungi Forage app at $FAPP (build it first)"
  fi
fi

rm -rf "$TMP"
if (( fails )); then print "RED: $fails failing"; exit 1; else print "GREEN: all pass"; exit 0; fi
