# T2: a job for local-materials (one photo -> a set of maps)

Template T2 of field-intake (v0, Sat 19 Dec 2026, W1070). Source: `B/plans/PLAN-field-intake-1219.md` part 3; every quoted line was re-read by the plan run on Sat 19 Dec. Re-read the target skill's file before sending: its line numbers move.
Fill every `<angle bracket>` from the intake record. Send nothing until `python3 -I scripts/intake_check.py records/<id>.md` passes.
Short names: FD = forest-dressing, BP = blender-to-phone, SP = fungi-species-profile, MB = fungi-mushroom-builder, BH = fungi-bug-hunt (all `NW/.claude/skills/<name>/SKILL.md`, NW = `G/night-run/wt/newgrowth-wood`), LM = `~/.claude/skills/local-materials/SKILL.md`, RC = `~/.claude/skills/blender-render/references/realism-critic.md`, PJ = `B/tools/pair_judge.py`, SH = `B/plans/PLAN-shadow-skill-1219.md`, LIB = `~/YOUR-FOLDER/Field-Photos`.

**When to use:** a texture route, and only when `consent.texture_source` reads "said" with his quote and its row (V268). The validator refuses it otherwise (refusals 1, 3 and 4).

```
FROM: field-intake record <FI-YYYYMMDD-nn>, route "<route name>"
LUKE'S WORDS: <row>: "<his words, word for word>"
WHAT HE SENT: <file>, sha256 <64 characters>, in LIB at <path>. What it shows: <one line from the record's table>.
CONSENT: texture_source = <said, V<row>: "..." | needs his yes>. art_edit = <said, V<row>: "..." | needs his yes>.

INPUTS: `make_maps.sh <photo.jpg> <out_dir> <preset> [equalize 0..1]` (LM:36), presets soil, moss, bark, gravel (LM:37): `<preset>`; the patch's real width in metres (LM:33): `<width, or "estimate">`; the photo's full path in LIB, given outright: `<path>` (LM:14 names another folder). The colour choice, stated for this surface and never left to a default: `<pattern only | keep the photo's colour>`. LM:16-18 says pattern only unless the photo shows "the very surface"; FD:73 says keep the photo's own colour on bark; MB:82 says surface only for mushrooms. For a phone-forest floor tile: pattern only, colour to the light picture (`references/how-the-floor-is-drawn.md`). Source species `<...>`, target species `<...>`; source region `<...>`, target region `<...>`; when the two regions differ, the row of Luke's that allows it, word for word: `<region_allowed_by: V409: "The texture files can be used both for Norway and Oregon because the ecotype is the same.">`, and his yes must name the forest.
BASE: none of its own; it runs inside the calling card's lane.
HELD: the output is a folder of maps; nothing enters a forest file here.
CHECKS: red-then-green: `<seams or repeats seen in the 2 x 2 sheet>` -> no repeats or seams in the crop (LM:66); mean colour before and after within a few per cent (LM:58-59). Versions (T11): a look round makes 2 or 3 rough versions, each differing in one named way, under a time cap; fill T11's VERSIONS block on the card; `python3 -I scripts/versions_check.py <the card>` prints GREEN before the card is filed.
PICTURE TO LUKE: the same frame before and after (LM:64). Versions (T11): one sheet, TODAY | the versions, the same frame; Luke picks; only the winner is finished; a fresh re-check card (a critic that never saw the round, the finished winner against TODAY).
```

**Luke-only, in every template:** his yes in words before any picture of the game's is changed or saved (until then this job makes pictures only); the go before any look joins the game line; anything on his phone; taking new photos; naming a species; his field words; any deletion or compression.

**Notes:** LM's "adopt only on a gain of 1 point" (LM:65) is logged as a note; the game rule is "realism logged, not gated". Known fault: `make_maps.sh` smeared shadows on W63 (BP:192), so the road tiles with its own `tile_cut.py` (not made yet, W1074).
