# T8: the realism critic (a look target)

Template T8 of field-intake (v0, Sat 19 Dec 2026, W1070; the When-to-use, CHECKS and PICTURE lines changed Sun 20 Dec 2026, W1147). Source: `B/plans/PLAN-field-intake-1219.md` part 3; every quoted line was re-read by the plan run on Sat 19 Dec. Re-read the target skill's file before sending: its line numbers move.
Fill every `<angle bracket>` from the intake record. Send nothing until `python3 -I scripts/intake_check.py records/<id>.md` passes.
Short names: FD = forest-dressing, BP = blender-to-phone, SP = fungi-species-profile, MB = fungi-mushroom-builder, BH = fungi-bug-hunt (all `NW/.claude/skills/<name>/SKILL.md`, NW = `G/night-run/wt/newgrowth-wood`), LM = `~/.claude/skills/local-materials/SKILL.md`, RC = `~/.claude/skills/blender-render/references/realism-critic.md`, PJ = `B/tools/pair_judge.py`, SH = `B/plans/PLAN-shadow-skill-1219.md`, LIB = `~/YOUR-FOLDER/Field-Photos`.

**When to use:** any picture Luke will see, after the side-by-side judges of T9, which are asked first. Realism is logged, not gated. **No critic has reached the keep mark** (about 85 % agreement with Luke on the locked share, V407; `B/critic/labels-luke/AGREEMENT.md`, Sun 20 Dec 2026), so this score decides nothing between two looks: every close call goes to Luke's eye as a side-by-side (`B/sheets/VERDICTS-1217.md`).

```
FROM: field-intake record <FI-YYYYMMDD-nn>, route "<route name>"
LUKE'S WORDS: <row>: "<his words, word for word>"
WHAT HE SENT: <file>, sha256 <64 characters>, in LIB at <path>. What it shows: <one line from the record's table>.
CONSENT: texture_source = <said, V<row>: "..." | needs his yes>. art_edit = <said, V<row>: "..." | needs his yes>.

INPUTS: and nothing else: "only the image(s), the subject in a few words, the target, and optionally a real reference photo" (RC:40-41): `<image paths>`, `<subject>`, target 8. Never the builder's notes, never which picture is ours.
BASE: none.
HELD: none needed (it reads pictures and writes a score; no game file).
CHECKS: red-then-green: `<the score before>` -> `<the score after>`, logged only. One real photo mixed in under a neutral name (RC:45); three critics, the median, for anything Luke sees (RC:51); a critic that scores a real photo under 8 is discounted (RC:49). Beside the score, print its agreement with Luke, as it stands in AGREEMENT.md: "on Luke's past pairs this score put his pick clearly higher in 3 of 8 locked pairs and 4 of 11 open ones: LOGGED ONLY, not yet shown". A gap under 0.5 between two pictures is written "cannot tell" (`B/critic/NOISE.md`). A winner is re-checked by a fresh critic that never saw the round, against TODAY (the game as it stands when the round starts), side by side (T9).
PICTURE TO LUKE: the score line on the sheet, output form RC:75-80, with its agreement number beside it (the CHECKS line).
```

**Luke-only, in every template:** his yes in words before any picture of the game's is changed or saved (until then this job makes pictures only); the go before any look joins the game line; anything on his phone; taking new photos; naming a species; his field words; any deletion or compression.

The agent exists: `realism-critic` (`~/.claude/agents/realism-critic.md`).
