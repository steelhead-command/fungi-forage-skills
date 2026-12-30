#!/bin/zsh
# field-intake self-check and tamper lock (V407 upgrade 10, Sun 20 Dec 2026). Costs no tokens.
# Run it before and after any edit to this skill.
#   zsh check.zsh            scripts parse + self-tests + frozen parts unchanged + the last refreeze is a real row of Luke's
#   zsh check.zsh --quick    the frozen parts and the refreeze line only (no self-test run)
#   zsh check.zsh --refreeze V123 "Luke's words" [path/to/DECISIONS-V5.md]
#        Only after Luke OK'd a change to a frozen part, and only by the session he said it to
#        (never by the improve loop). His words must already stand in that DECISIONS row.
# Never edited by the improve loop. Modelled on fable-game-plan's check.zsh.
set -u
here=${0:A:h}
cd "$here" || exit 2
tmp=$(mktemp -d "${TMPDIR:-/tmp}/field-intake-check.XXXXXX") || exit 2
trap 'rm -rf "$tmp"' EXIT
export PYTHONDONTWRITEBYTECODE=1
bad=0
SKILL=field-intake
PY=(python3 -I)                      # this skill's scripts need PIL only and run as python3 -I

sum() { shasum -a 256 | cut -d' ' -f1 }
# The lines of a file from the heading line $2 up to the next heading of the same or a higher level.
section() { awk -v h="$2" '!on && $0==h { on=1; lvl=match($0,/[^#]/)-1; print; next } on { if ($0 ~ /^#+ / && match($0,/[^#]/)-1 <= lvl) exit; print }' "$1" }
# Every line of a file that starts with $2.
lines_from() { awk -v p="$2" 'index($0,p)==1' "$1" }

# Frozen = everything that sets this skill's exam: the rules, the eight refusals, the pass marks, the list of what the
# loop never changes, the three scripts that carry a self-test, the golden files, what a critic is shown and asked,
# and the METRICS rows that stood on the day of the freeze ($1 = how many lines of METRICS.csv).
frozen_now() {
  local f n=$1
  for f in check.zsh scripts/intake_check.py scripts/versions_check.py scripts/photo_match.py; do
    print "$(sum < "$f")  $f"
  done
  for f in ${(f)"$(print -l golden/routing/*.txt(N) golden/versions/*.txt(N) golden/IMG_2217/*(N.) | LC_ALL=C sort)"}; do   # one fixed order on every Mac
    print "$(sum < "$f")  $f"
  done
  print "$(awk '/^after:/{skip=1} /^---$/{skip=0} !skip' records/FI-20261219-01.md | sum)  records/FI-20261219-01.md without its after: lines (the routing golden record)"
  print "$(awk '/^```example/{on=1} on{print} on && /^```$/{on=0}' templates/T11-versions-round.md | sum)  templates/T11-versions-round.md, the worked example block"
  print "$(section SKILL.md '## 2. Rules (quoted)' | sum)  SKILL.md part 2, the rules lines"
  print "$(section SKILL.md '### What the validator refuses (frozen; the improve loop cannot loosen it)' | sum)  SKILL.md, the eight refusals and the self-test line"
  print "$(lines_from SKILL.md '**Pass marks**' | sum)  SKILL.md, the pass-marks line"
  print "$(lines_from SKILL.md '**Never changed by the improve loop**' | sum)  SKILL.md, the never-changed line"
  print "$(lines_from templates/T8-realism-critic.md 'INPUTS:' | sum)  templates/T8, what the critic is shown (the INPUTS line)"
  print "$(lines_from templates/T9-blind-judges.md 'INPUTS:' | sum)  templates/T9, what the judges are shown and asked (the INPUTS line)"
  print "$(lines_from references/photo-to-forest.md '**Blind accuracy critic.**' | sum)  references/photo-to-forest.md, the blind accuracy critic paragraph"
  print "$(head -n "$n" METRICS.csv | sum)  METRICS.csv, lines 1 to $n (the header and the rows on the day of the freeze)"
}
frozen_rows() { sed -n 's/^.*  METRICS\.csv, lines 1 to \([0-9][0-9]*\) .*$/\1/p' FROZEN.sha256 2>/dev/null | head -n 1 }
exam_id() { shasum -a 256 < FROZEN.sha256 | cut -c1-8 }
row_holds() { grep -E -- "^- $1 \(" "$3" | grep -qF -- "$2" }      # row, words, DECISIONS file

if [[ "${1:-}" == "--refreeze" ]]; then
  row=${2:-}; words=${3:-}; decisions=${4:-${FI_DECISIONS:-$here/../../DECISIONS-V5.md}}
  if [[ ! "$row" =~ '^V[0-9]+$' || ${#words} -lt 12 ]]; then
    print "refreeze needs the DECISIONS row and Luke's words (12 letters or more): zsh check.zsh --refreeze V123 \"his words\". Nothing changed."; exit 2
  fi
  if [[ ! -f "$decisions" ]]; then
    print "refreeze cannot find DECISIONS-V5.md (give its path as the last argument). Nothing changed."; exit 2
  fi
  if ! row_holds "$row" "$words" "$decisions"; then
    print "refreeze refused: row $row of DECISIONS-V5.md does not hold those words. Nothing changed."; exit 2
  fi
  old="none"; [[ -f FROZEN.sha256 ]] && old=$(exam_id)
  frozen_now "$(wc -l < METRICS.csv | tr -d ' ')" > FROZEN.sha256
  print -r -- "- $(date '+%Y-%m-%d %H:%M') REFREEZE: exam $old -> $(exam_id). $row, Luke: \"$words\"" >> CHANGELOG.md
  print "Frozen parts recorded (exam $(exam_id)); $row and Luke's words logged in CHANGELOG.md."
  exit 0
fi
quick=0; [[ "${1:-}" == "--quick" ]] && quick=1

if (( ! quick )); then
  # 1. Every script parses.
  for f in scripts/*.py; do
    if "${PY[@]}" -c 'import ast,sys; ast.parse(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1])' "$f" 2> "$tmp/parse"; then
      print "ok    $f parses"
    else
      print "FAIL  $f does not parse:"; sed 's/^/      /' "$tmp/parse" | tail -n 3; bad=1
    fi
  done

  # 2. The self-tests, each with the closing line it must print.
  selftest() {  # label, the line it must print, command...
    local label=$1 want=$2; shift 2
    if nice "$@" > "$tmp/out" 2>&1 && grep -qF -- "$want" "$tmp/out"; then
      print "ok    $label: $want"
    else
      print "FAIL  $label: wanted \"$want\", got: $(tail -n 1 "$tmp/out")"; bad=1
    fi
  }
  selftest "the validator's self-test" "SELFTEST PASS: 19 of 19 as wanted" "${PY[@]}" scripts/intake_check.py --selftest
  selftest "the look-card check's self-test" "SELFTEST PASS: 11 of 11 as wanted" "${PY[@]}" scripts/versions_check.py --selftest
  selftest "the look-card check on T11's worked example" "GREEN: the card names its versions" "${PY[@]}" scripts/versions_check.py --example templates/T11-versions-round.md
  selftest "the photo match's self-test" "SELFTEST PASS" "${PY[@]}" scripts/photo_match.py --selftest
fi

# 3. The frozen parts are what Luke last approved.
if [[ ! -f FROZEN.sha256 ]]; then
  print "FAIL  FROZEN.sha256 is missing"; bad=1
else
  n=$(frozen_rows)
  if [[ -z "$n" ]]; then
    print "FAIL  FROZEN.sha256 has no METRICS.csv line"; bad=1
  elif frozen_now "$n" | diff FROZEN.sha256 - > "$tmp/diff"; then
    print "ok    frozen parts unchanged (rules, refusals, pass marks, self-tests, golden files, critic lines, past METRICS rows). Exam $(exam_id)"
  else
    print "FAIL  a frozen part changed without Luke's OK:"; grep '^[<>]' "$tmp/diff" | sed 's/^/      /'
    print "      (< is the fingerprint Luke last approved, > is the file as it is now.)"
    print "      Undo that edit. The improve loop never refreezes."
    bad=1
  fi

  # 4. The fingerprints themselves were last recorded with a row of Luke's (the board has no git history to witness it).
  last=$(grep -E '^- [0-9-]+ [0-9:]+ REFREEZE: exam ' CHANGELOG.md | tail -n 1)
  if [[ -z "$last" ]]; then
    print "FAIL  CHANGELOG.md has no REFREEZE line: FROZEN.sha256 was not recorded by check.zsh --refreeze"; bad=1
  elif [[ "$last" != *"-> $(exam_id). "* ]]; then
    print "FAIL  FROZEN.sha256 (exam $(exam_id)) is not the one the last REFREEZE line in CHANGELOG.md recorded:"; print -r -- "      $last"
    print "      FROZEN.sha256 was changed by hand. Put it back."; bad=1
  else
    lrow=$(print -r -- "$last" | sed -n 's/^.*-> [0-9a-f]*\. \(V[0-9]*\), Luke: ".*"$/\1/p')
    lwords=$(print -r -- "$last" | sed -n 's/^.*-> [0-9a-f]*\. V[0-9]*, Luke: "\(.*\)"$/\1/p')
    decisions=${FI_DECISIONS:-$here/../../DECISIONS-V5.md}
    if [[ -z "$lrow" || -z "$lwords" ]]; then
      print "FAIL  the last REFREEZE line names no row or no words of Luke's"; bad=1
    elif [[ ! -f "$decisions" ]]; then
      print "NOTE  DECISIONS-V5.md is not beside this copy of the skill, so the last refreeze ($lrow) was not held against it"
    elif row_holds "$lrow" "$lwords" "$decisions"; then
      print "ok    the last refreeze names $lrow, and that row holds those words"
    else
      print "FAIL  the last REFREEZE line names $lrow, but that row of DECISIONS-V5.md does not hold its words"; bad=1
    fi
  fi
fi

# 5. In the repo, show whether the fingerprints differ from the last commit (history is the outside witness).
if [[ "$here" == */.claude/skills/* ]] && git -C "$here" ls-files --error-unmatch FROZEN.sha256 > /dev/null 2>&1; then
  if git -C "$here" diff --quiet HEAD -- FROZEN.sha256; then
    print "ok    FROZEN.sha256 is the committed one"
  else
    print "NOTE  FROZEN.sha256 differs from the last commit: a refreeze is waiting. Commit it alone, with the DECISIONS row in the message."
  fi
fi

if (( bad )); then print "CHECK FAILED"; else print "CHECK PASSED (exam $(exam_id))"; fi
exit $bad
