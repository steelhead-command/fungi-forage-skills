# T10: a job for forest-light (the forests' baked light: tints, brightness, "is this picture what the game draws")

Template T10 of field-intake (v0, Sat 19 Dec 2026, W1124). Source: `B/plans/PLAN-light-skill-1219.md` parts 2 and 3; every quoted line was re-read by W1124 on Sat 19 Dec. Re-read the target skill's file before sending: its line numbers move.
Fill every `<angle bracket>` from the intake record. Send nothing until `python3 -I scripts/intake_check.py records/<id>.md` passes.
Short names: FL = `B/skills-draft/forest-light/SKILL.md` (the forest-light skill, a draft on the board), LR = `B/skills-draft/forest-light/references/light-rule.md`, GS = `B/skills-draft/ground-shadows/SKILL.md`, LIB = `~/YOUR-FOLDER/Field-Photos`, NW = `G/night-run/wt/sunday-candidate` (the game line).

**When to use:** he sent something that shows how bright, how coloured or how dark a surface is under forest light (a trunk foot against the floor, moss against bark, an orange or grey floor), or he says a game picture is too bright, too orange, too grey, or does not look like the render he was shown. Shade where wood meets the ground goes to T4 (ground-shadows), not here.

```
FROM: field-intake record <FI-YYYYMMDD-nn>, route "<route name>"
LUKE'S WORDS: <row>: "<his words, word for word>"
WHAT HE SENT: <file>, sha256 <64 characters>, in LIB at <path>. What it shows: <one line from the record's table>.
CONSENT: texture_source = <said, V<row>: "..." | needs his yes>. art_edit = <said, V<row>: "..." | needs his yes>.
NORWAY: V409 (Luke, 20 Dec) replaces the V360 bar: "The texture files can be used both for Norway and Oregon because the ecotype is the same." A texture still needs his yes for that file and that forest (V268). This job is about light: it takes NUMBERS from his footage, no dots.

INPUTS: the input forest file and its sha256: `<file>`, `<sha256>`; the piece or pieces by name: `<names>`; the change asked: `<darker | lighter | a tint | "does the still match the game">`. His target, as numbers from `photo_match.py`: `<brightness ratio, colour strength>` (a target, from a picture).
ASK THE RULE FIRST: `python3 B/skills-draft/forest-light/scripts/light_rule.py <forest file>`: is each named piece colour-lit or grey-lit in THIS forest? The skill's rule and numbers are its own: read FL parts 3 and 4 and LR, do not copy numbers into this prompt.
BASE: none; no game branch.
HELD: pictures only until his yes to the art edit; then a delivery folder. A grey-lit piece takes no tint in its light (FL recipe R3); a tint goes into its colour picture or onto its own faces. Nothing changes which pieces get coloured light (FL recipe R6: a held code card).
CHECKS: red-then-green: `light_lint.py <game line's forest file> <the changed forest file>` must not print LOST COLOUR; then a game-light still; then the Simulator pair with `truth_check.py` (FL part 7). This road never sets a second pass mark for them. Versions (T11): a look round makes 2 or 3 rough versions, each differing in one named way, under a time cap; fill T11's VERSIONS block on the card; `python3 -I scripts/versions_check.py <the card>` prints GREEN before the card is filed.
PICTURE TO LUKE: GAME BEFORE | GAME AFTER | BLENDER (FL recipe R4). Versions (T11): when the change has more than one way to go, GAME AFTER is 2 or 3 versions on one sheet, same views; Luke picks; only the winner is finished; a fresh re-check card (a critic that never saw the round, the finished winner against TODAY).
```

**Luke-only, in every template:** his yes in words before any picture of the game's is changed or saved (until then this job makes pictures only); the go before any look joins the game line; anything on his phone; taking new photos; naming a species; his field words; any deletion or compression.
