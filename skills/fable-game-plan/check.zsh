#!/bin/zsh
# fable-game-plan self-check. Costs no tokens. Run it before and after any edit to this skill.
#   zsh check.zsh        script parses + dry run with fake agents + frozen parts unchanged + no coaching words
#   zsh check.zsh --refreeze V123 "Luke's words" [path/to/DECISIONS-V5.md]
#        Only after Luke OK'd a change to a frozen part, and only by the session he said it to
#        (never by the improve loop). His words must already stand in that DECISIONS row.
# Never edited by the improve loop.
set -u
here=${0:A:h}
cd "$here" || exit 2
tmp=$(mktemp -d "${TMPDIR:-/tmp}/fgp-check.XXXXXX") || exit 2
trap 'rm -rf "$tmp"' EXIT
bad=0

# Frozen = everything that sets the exam or the tree. In plan-tree.js that is the whole file except the
# wording inside the strings of the one editable block: the block's code, with its strings blanked, is frozen too.
editable_block() { sed -n '/^\/\/ EDITABLE-BEGIN$/,/^\/\/ EDITABLE-END$/p' plan-tree.js }
frozen_now() {
  local f
  for f in rubric.md SKILL.md run-cost.py check.zsh selftest.mjs; do
    print "$(shasum -a 256 < "$f" | cut -d' ' -f1)  $f"
  done
  print "$(sed '/^\/\/ EDITABLE-BEGIN$/,/^\/\/ EDITABLE-END$/d' plan-tree.js | shasum -a 256 | cut -d' ' -f1)  plan-tree.js outside the editable block"
  print "$(editable_block | perl -0pe 's/`[^`]*`/``/g; s/\x27[^\x27\n]*\x27/\x27\x27/g' | shasum -a 256 | cut -d' ' -f1)  plan-tree.js editable block, code with strings blanked"
}
exam_id() { shasum -a 256 < FROZEN.sha256 | cut -c1-8 }

if [[ "${1:-}" == "--refreeze" ]]; then
  row=${2:-}; words=${3:-}; decisions=${4:-${FGP_DECISIONS:-$here/../../DECISIONS-V5.md}}
  if [[ -z "$row" || -z "$words" ]]; then
    print "refreeze needs the DECISIONS row and Luke's words: zsh check.zsh --refreeze V123 \"his words\". Nothing changed."; exit 2
  fi
  if [[ ! -f "$decisions" ]]; then
    print "refreeze cannot find DECISIONS-V5.md (give its path as the last argument). Nothing changed."; exit 2
  fi
  if ! grep -F -- "**$row " "$decisions" | grep -qF -- "$words"; then
    print "refreeze refused: row $row of DECISIONS-V5.md does not hold those words. Nothing changed."; exit 2
  fi
  old=$(exam_id 2>/dev/null)
  frozen_now > FROZEN.sha256
  print -- "- $(date '+%Y-%m-%d %H:%M') REFREEZE: exam $old -> $(exam_id). $row, Luke: \"$words\"" >> CHANGELOG.md
  print "Frozen parts re-recorded (exam $(exam_id)); $row and Luke's words logged in CHANGELOG.md."
  exit 0
fi

# 1. The workflow script parses. The workflow runner wraps the body in an async function,
#    so the copy keeps the meta block as it is and wraps the rest the same way.
if [[ "$(head -n 1 plan-tree.js)" != "export const meta = {" ]]; then
  print "FAIL  plan-tree.js must start with: export const meta = {"; bad=1
fi
end=$(awk '/^}/ { print NR; exit }' plan-tree.js)
{
  head -n "$end" plan-tree.js
  print 'export async function body(args, agent, parallel, pipeline, phase, log, budget, workflow) {'
  tail -n +"$((end + 1))" plan-tree.js
  print '}'
} > "$tmp/plan-tree.mjs"
if node --check "$tmp/plan-tree.mjs"; then print "ok    plan-tree.js parses (node --check)"; else print "FAIL  plan-tree.js does not parse"; bad=1; fi
if grep -nE 'Date\.now|Math\.random|new Date\(\)' plan-tree.js; then
  print "FAIL  plan-tree.js uses a clock or random call (workflows forbid them)"; bad=1
fi

# 2. Dry run with fake agents: tree, cap, blind critic, gate, score sums.
if node selftest.mjs "$tmp/plan-tree.mjs"; then print "ok    dry run"; else print "FAIL  dry run"; bad=1; fi

# 3. The frozen parts are what Luke last approved.
if [[ "$(grep -c '^// EDITABLE-BEGIN$' plan-tree.js)" != 1 || "$(grep -c '^// EDITABLE-END$' plan-tree.js)" != 1 ]]; then
  print "FAIL  plan-tree.js must have exactly one EDITABLE-BEGIN line and one EDITABLE-END line"; bad=1
fi
if [[ ! -f FROZEN.sha256 ]]; then
  print "FAIL  FROZEN.sha256 is missing"; bad=1
elif frozen_now | diff FROZEN.sha256 - > "$tmp/diff"; then
  print "ok    frozen parts unchanged (rubric, gate, tree, critic, skill steps, cost reader, editable block's code). Exam $(exam_id)"
else
  print "FAIL  a frozen part changed without Luke's OK:"; grep '^[<>]' "$tmp/diff" | sed 's/^/      /'
  print "      Undo that edit. The improve loop never refreezes."
  bad=1
fi

# 4. What the loop may edit (builder guidance, carried lessons) must not coach for the exam.
words='critic|rubric|scor(e|es|ed|ing)|(^|[^a-z])exam($|[^a-z])|(^|[^a-z])grad(e|es|ed|ing)($|[^a-z])|reviewer|checker|examiner|judge'
editable_block > "$tmp/editable"
if grep -o '\${[^}]*}' "$tmp/editable" | grep -vxF -e '${max}' -e '${PLAN_SHAPE}' > "$tmp/interp" || grep -n '\\`' "$tmp/editable" >> "$tmp/interp"; then
  sed 's/^/      /' "$tmp/interp"
  print "FAIL  the editable block may only use \${max} and \${PLAN_SHAPE} inside its strings, and no escaped backticks (found the above)"; bad=1
fi
sed -n '/^## Carry into every run/,/^## /p' LESSONS.md | grep -v '^## ' | grep -v '^(' > "$tmp/carry"
if (cd "$tmp" && grep -niE "$words" editable carry) > "$tmp/coaching"; then
  sed 's/^/      /' "$tmp/coaching"
  print "FAIL  builder guidance or a carried lesson talks about the critic or the score (lines above). Say what a good plan needs, not what the exam wants."; bad=1
else
  print "ok    no coaching words in the builder guidance or the carried lessons"
fi
if (( $(grep -c '^- ' "$tmp/carry") > 10 )); then print "FAIL  the carry list has more than 10 lessons; prune it"; bad=1; fi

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
