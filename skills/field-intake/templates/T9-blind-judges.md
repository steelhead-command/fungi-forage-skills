# T9: the blind judges (is ours as real as the photo? which is closer to his photo?)

Template T9 of field-intake (v0, Sat 19 Dec 2026, W1070; the When-to-use, CHECKS and PICTURE lines changed Sun 20 Dec 2026, W1147). Source: `B/plans/PLAN-field-intake-1219.md` part 3; every quoted line was re-read by the plan run on Sat 19 Dec. Re-read the target skill's file before sending: its line numbers move.
Fill every `<angle bracket>` from the intake record. Send nothing until `python3 -I scripts/intake_check.py records/<id>.md` passes.
Short names: FD = forest-dressing, BP = blender-to-phone, SP = fungi-species-profile, MB = fungi-mushroom-builder, BH = fungi-bug-hunt (all `NW/.claude/skills/<name>/SKILL.md`, NW = `G/night-run/wt/newgrowth-wood`), LM = `~/.claude/skills/local-materials/SKILL.md`, RC = `~/.claude/skills/blender-render/references/realism-critic.md`, PJ = `B/tools/pair_judge.py`, SH = `B/plans/PLAN-shadow-skill-1219.md`, LIB = `~/YOUR-FOLDER/Field-Photos`.

**When to use:** first, on any look target: side by side is the first tool asked, before the realism score of T8. On Luke's own past answers the side-by-side judge agreed with him on 14 of 19 pairs and the score out of ten on 7 of 19 (`B/critic/labels-luke/AGREEMENT.md`, Sun 20 Dec 2026). **No critic has reached the keep mark** (about 85 % on the locked share, V407; the pair judge reached 6 of 8, one pair short), so no judge gates: the tally is logged, and every close call goes to Luke's eye as a side-by-side (`B/sheets/VERDICTS-1217.md`). Two different questions, two tools. "As real as the photo", **old growth only**: the board's pair judge. "Which is closer to his photo": the skill's own three-up judge.

```
FROM: field-intake record <FI-YYYYMMDD-nn>, route "<route name>"
LUKE'S WORDS: <row>: "<his words, word for word>"
WHAT HE SENT: <file>, sha256 <64 characters>, in LIB at <path>. What it shows: <one line from the record's table>.
CONSENT: texture_source = <said, V<row>: "..." | needs his yes>. art_edit = <said, V<row>: "..." | needs his yes>.

INPUTS: pair judge: `python3 -I tools/pair_judge.py prepare NAME pairs.tsv [--judges 3] [--seed N] [--question "..."]` (PJ:3), columns `id kind A_label A_path A_box B_label B_path B_box` (PJ:5), kind `photo` (PJ:6), game box `0,480,1206,2370` (PJ:7), then `tally NAME` (PJ:14). Left without `--question` it asks its fixed old-growth question (PJ:23, "a real old conifer forest"); for another subject pass `--question "Which of these two is the better <subject>? Answer left, right or cannot tell."` Three-up judge: `closer_judge.py` [p, not made yet, W1073]: his photo in the middle, before and after left and right in random order, no labels, one fresh judge a prompt, the sharper picture shrunk first. Question: "Which side is closer to the middle picture in colour and in how the wood meets the ground? Left, right or cannot tell."
BASE: none.
HELD: none needed (it reads pictures; no game file).
CHECKS: red-then-green: two controls first. A control pair (the same picture twice) must come back "cannot tell". Shuffled labels: the wanted side dealt out at random over the same votes must agree at 65 % or less [p: `B/critic/agree.py` runs this on Luke's labelled pairs; for a new round's pairs it is not built]. A run whose control fails is written "control failed: not counted" -> then "after" wins 2 of 3 pairs, each with more than half the judges [p]. Three judges at the least, the sides swapped from judge to judge (V407). A winner is re-checked by a fresh critic that never saw the round, against TODAY (the game as it stands when the round starts), side by side.
PICTURE TO LUKE: the tally on the sheet, k of n, with both controls beside it.
```

**Luke-only, in every template:** his yes in words before any picture of the game's is changed or saved (until then this job makes pictures only); the go before any look joins the game line; anything on his phone; taking new photos; naming a species; his field words; any deletion or compression.
