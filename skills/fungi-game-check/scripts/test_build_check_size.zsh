#!/bin/zsh
# W239d test for the size line in build_check.zsh (hq-plan P6: "under Apple's 4 GB limit").
#   zsh test_build_check_size.zsh [testName ...]     (no names = all)
# Builds nothing and launches nothing. Each case makes a tiny fake app folder (Info.plist + one sparse file)
# under build/w239d-size-tmp/ and runs the check on it. A sparse file takes no real disk space.
#
# What the check is expected to do (W239d):
#   - print "base app: X GB / 4.0 GB" for every build, X = the app's size in GB (1 GB = 1e9 bytes) with one decimal.
#     X counts each file's full length (a sparse file counts its whole length, as Apple counts the unpacked app),
#     so a fake app holding a 4.3e9-byte sparse file reads "4.3 GB".
#   - for Beta and Release builds at 4.0 GB or more: print a line starting "FAIL" that names the 4.0 GB limit,
#     and exit 1.
#   - for Debug builds (all 27 stands inside on purpose): print the size line, never the size FAIL.
# The fake apps hold no listed art, so the art part of the check fails them too; these cases therefore read the
# size line and the size FAIL line, and use the exit code only where the size alone must fail it.
#
# W246 (RESULT-W207 line 18: "nothing tests they agree"): on a Beta build the Oregon stands in the app (every
# oregon_<D#S#>_scene.json; the tables are not stands) must equal GameStore.showcaseStands, read from
# FungiV5/Sources/GameStore.swift. Expected of the check:
#   - match: print a line starting "stands:" that says the Beta's stands match the showcase stands, and no stands FAIL.
#   - one missing (or one extra): print a line starting "FAIL" that names "showcase" and the stand, and exit 1.
#   - Debug (all 27 inside on purpose): no stands FAIL.
# The fake stand apps also hold no listed art, so these cases read the lines; exit 1 is checked but not alone.
setopt pipefail
HERE=${0:A:h}
REPO=${HERE:h:h:h:h}
CHECK=$HERE/build_check.zsh
TMP=$REPO/build/w239d-size-tmp
LIMIT_LINE='4.0 GB'
fails=0
pass() { print "PASS  $1" }
fail() { print "FAIL  $1"; (( fails++ )) }

fake_app() { # fake_app <case> <Debug|Beta|Release> <bytes> -> prints the app path
  local d="$TMP/$1/$2-iphonesimulator/FungiV5.app"
  rm -rf "$TMP/$1"; mkdir -p "$d"
  /usr/bin/python3 -I - "$d" "$3" <<'PY'
import os, plistlib, sys
d, n = sys.argv[1], int(sys.argv[2])
with open(os.path.join(d, "Info.plist"), "wb") as f:
    plistlib.dump({"DTPlatformName": "iphonesimulator", "CFBundleExecutable": "FungiV5"}, f)
with open(os.path.join(d, "big.bin"), "wb") as f:
    f.truncate(n)   # sparse: full length, no blocks written
PY
  print -r -- "$d"
}
showcase() { # the nine ids from GameStore.showcaseStands, one per line
  grep -E 'static let showcaseStands' "$REPO/FungiV5/Sources/GameStore.swift" | grep -oE '"D[0-9]S[0-9]"' | tr -d '"'
}
fake_stands_app() { # fake_stands_app <case> <config> <ids...> -> prints the app path (scene files loose, as in the app)
  local c=$1 cfg=$2; shift 2
  local d="$TMP/$c/$cfg-iphonesimulator/FungiV5.app"
  rm -rf "$TMP/$c"; mkdir -p "$d"
  /usr/bin/python3 -I -c 'import plistlib,sys; plistlib.dump({"DTPlatformName": "iphonesimulator", "CFBundleExecutable": "FungiV5"}, open(sys.argv[1], "wb"))' "$d/Info.plist"
  print '{}' > "$d/oregon_table_v2_scene.json"
  print '{}' > "$d/alder_creek_scene.json"
  local id; for id in $@; do print '{}' > "$d/oregon_${id}_scene.json"; done
  print -r -- "$d"
}
stands_fail() { print -r -- "$OUT" | grep -E '^FAIL' | grep -i 'showcase' }
run_check() { # run_check <app> -> sets OUT and RC
  if [[ -f $CHECK ]]; then OUT=$(zsh "$CHECK" "$1" 2>&1); RC=$?; else OUT="(no check script)"; RC=127; fi
}
size_line() { print -r -- "$OUT" | grep -E '^base app: [0-9]+\.[0-9] GB / 4\.0 GB$' }
size_fail() { print -r -- "$OUT" | grep -E '^FAIL' | grep -F "$LIMIT_LINE" }
show() { print -r -- "$OUT" | grep -E '^(size|base app|FAIL|RESULT)' | grep -Ev '^FAIL  (missing|changed) ' | sed 's/^/      /' }

expect_fail() { # expect_fail <name> <config> <bytes> <want X>
  local app=$(fake_app $1 $2 $3); run_check $app
  local line=$(size_line)
  [[ $line == "base app: $4 GB / 4.0 GB" ]] && pass "$1: prints '$line'" \
    || { fail "$1: want 'base app: $4 GB / 4.0 GB', got '${line:-no size line}'"; show }
  [[ -n $(size_fail) ]] && pass "$1: prints a FAIL line naming the 4.0 GB limit" \
    || fail "$1: no FAIL line naming the 4.0 GB limit"
  (( RC == 1 )) && pass "$1: exits 1" || fail "$1: exit $RC, want 1"
}

sizeOverLimitFails()      { expect_fail sizeOverLimitFails Beta 4300000000 4.3 }
sizeAtLimitFails()        { expect_fail sizeAtLimitFails Beta 4000000000 4.0 }
releaseOverLimitFails()   { expect_fail releaseOverLimitFails Release 4300000000 4.3 }

sizeUnderLimitNoSizeFail() {
  local app=$(fake_app sizeUnderLimitNoSizeFail Beta 3900000000); run_check $app
  local line=$(size_line)
  [[ $line == "base app: 3.9 GB / 4.0 GB" ]] && pass "sizeUnderLimitNoSizeFail: prints '$line'" \
    || { fail "sizeUnderLimitNoSizeFail: want 'base app: 3.9 GB / 4.0 GB', got '${line:-no size line}'"; show }
  [[ -z $(size_fail) ]] && pass "sizeUnderLimitNoSizeFail: no size FAIL under the limit" \
    || fail "sizeUnderLimitNoSizeFail: size FAIL printed under the limit"
}

debugOverLimitNoSizeFail() {
  local app=$(fake_app debugOverLimitNoSizeFail Debug 4300000000); run_check $app
  local line=$(size_line)
  [[ $line == "base app: 4.3 GB / 4.0 GB" ]] && pass "debugOverLimitNoSizeFail: prints '$line'" \
    || { fail "debugOverLimitNoSizeFail: want 'base app: 4.3 GB / 4.0 GB', got '${line:-no size line}'"; show }
  [[ -z $(size_fail) ]] && pass "debugOverLimitNoSizeFail: Debug never gets the size FAIL" \
    || fail "debugOverLimitNoSizeFail: size FAIL printed for a Debug build"
}

betaStandsMatchShowcase() {
  local ids=($(showcase))
  (( ${#ids} == 9 )) || fail "betaStandsMatchShowcase: read ${#ids} showcase stands from GameStore.swift, want 9"
  local app=$(fake_stands_app betaStandsMatchShowcase Beta $ids); run_check $app
  [[ -n $(print -r -- "$OUT" | grep -E '^stands:' | grep -i 'match') ]] \
    && pass "betaStandsMatchShowcase: prints '$(print -r -- "$OUT" | grep -E '^stands:')'" \
    || { fail "betaStandsMatchShowcase: no 'stands: ... match' line"; show }
  [[ -z $(stands_fail) ]] && pass "betaStandsMatchShowcase: no stands FAIL" \
    || fail "betaStandsMatchShowcase: stands FAIL printed: $(stands_fail)"
}

betaStandMissingFails() {
  local ids=($(showcase)); local gone=${ids[-1]}
  local app=$(fake_stands_app betaStandMissingFails Beta ${ids[1,-2]}); run_check $app
  [[ -n $(stands_fail | grep -F "$gone") ]] && pass "betaStandMissingFails: FAIL line names showcase stand $gone" \
    || { fail "betaStandMissingFails: no FAIL line naming 'showcase' and $gone"; show }
  (( RC == 1 )) && pass "betaStandMissingFails: exits 1" || fail "betaStandMissingFails: exit $RC, want 1"
}

betaExtraStandFails() {
  local ids=($(showcase))
  local app=$(fake_stands_app betaExtraStandFails Beta $ids D2S1); run_check $app
  [[ -n $(stands_fail | grep -F D2S1) ]] && pass "betaExtraStandFails: FAIL line names extra stand D2S1" \
    || { fail "betaExtraStandFails: no FAIL line naming 'showcase' and D2S1"; show }
  (( RC == 1 )) && pass "betaExtraStandFails: exits 1" || fail "betaExtraStandFails: exit $RC, want 1"
}

debugAllStandsNoStandsFail() {
  local app=$(fake_stands_app debugAllStandsNoStandsFail Debug $(showcase) D2S1 D2S2 D9S3); run_check $app
  [[ -z $(stands_fail) ]] && pass "debugAllStandsNoStandsFail: Debug never gets the stands FAIL" \
    || fail "debugAllStandsNoStandsFail: stands FAIL printed for a Debug build: $(stands_fail)"
}

ALL=(sizeOverLimitFails sizeAtLimitFails releaseOverLimitFails sizeUnderLimitNoSizeFail debugOverLimitNoSizeFail
     betaStandsMatchShowcase betaStandMissingFails betaExtraStandFails debugAllStandsNoStandsFail)
names=(${@:-$ALL})
for t in $names; do
  (( ${ALL[(Ie)$t]} )) || { fail "unknown test $t"; continue }
  $t
done
rm -rf "$TMP"
if (( fails )); then print "RED: $fails failing"; exit 1; else print "GREEN: all pass"; exit 0; fi
