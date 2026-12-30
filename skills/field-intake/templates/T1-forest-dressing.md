# T1: a job for forest-dressing (floor cover, logs, stumps, ferns, layout)

Template T1 of field-intake (v0, Sat 19 Dec 2026, W1070). Source: `B/plans/PLAN-field-intake-1219.md` part 3; every quoted line was re-read by the plan run on Sat 19 Dec. Re-read the target skill's file before sending: its line numbers move.
Fill every `<angle bracket>` from the intake record. Send nothing until `python3 -I scripts/intake_check.py records/<id>.md` passes.
Short names: FD = forest-dressing, BP = blender-to-phone, SP = fungi-species-profile, MB = fungi-mushroom-builder, BH = fungi-bug-hunt (all `NW/.claude/skills/<name>/SKILL.md`, NW = `G/night-run/wt/newgrowth-wood`), LM = `~/.claude/skills/local-materials/SKILL.md`, RC = `~/.claude/skills/blender-render/references/realism-critic.md`, PJ = `B/tools/pair_judge.py`, SH = `B/plans/PLAN-shadow-skill-1219.md`, LIB = `~/YOUR-FOLDER/Field-Photos`.

**When to use:** he sent something that shows floor cover, logs, stumps, ferns or layout, and the route is a forest job.

```
FROM: field-intake record <FI-YYYYMMDD-nn>, route "<route name>"
LUKE'S WORDS: <row>: "<his words, word for word>"
WHAT HE SENT: <file>, sha256 <64 characters>, in LIB at <path>. What it shows: <one line from the record's table>.
CONSENT: texture_source = <said, V<row>: "..." | needs his yes>. art_edit = <said, V<row>: "..." | needs his yes>.

INPUTS: stand id `<D1S2>`; his files `<names>` in LIB, plus anything new in the drop folder (FD:20); for each, what it shows and a scale estimate (FD:20); his complaint in his words, sorted into FD's own categories "texture vs form, clipping, stumps, trees, foliage, background, seams" (FD:49): `<category>`; the V41 limits for that stand (FD:207).
BASE: Base: `origin/ls/v5-demo` at `<sha from git rev-parse origin/ls/v5-demo, read at the start>`. New branch `ls/<job>` [p]. Never main. Never commit to `ls/v5-demo`. Never branch from the local name `ls/v5-demo`.
HELD: "Keep every kit change behind one switch" (FD:339), switch `<name>` [p]; say plainly which builds carry the art (FD:345).
CHECKS: red-then-green: `<what is red today>` -> `<what green reads>`. Plus `Art/engine/alder_creek/tools/seethrough_test.py` on every export (FD:38); ground clearance 20 cm or more at every camera (FD:48); look stills with Backfacing -> Transparent (FD:46). Versions (T11): a look round makes 2 or 3 rough versions, each differing in one named way, under a time cap; fill T11's VERSIONS block on the card; `python3 -I scripts/versions_check.py <the card>` prints GREEN before the card is filed.
PICTURE TO LUKE: before/after sheets at the same cameras (FD:50); two blind critics (FD:49); judged at phone size (FD:222); realism logged, not gated (FD:53). Versions (T11): one sheet, TODAY | the versions, same cameras; Luke picks; only the winner is finished; a fresh re-check card (a critic that never saw the round, the finished winner against TODAY).
```

**Luke-only, in every template:** his yes in words before any picture of the game's is changed or saved (until then this job makes pictures only); the go before any look joins the game line; anything on his phone; taking new photos; naming a species; his field words; any deletion or compression.

**Carried rule:** flat for two rounds means change the source (FD:83, FD:223).
