# T6: a job for fungi-mushroom-builder (the model of a named mushroom)

Template T6 of field-intake (v0, Sat 19 Dec 2026, W1070). Source: `B/plans/PLAN-field-intake-1219.md` part 3; every quoted line was re-read by the plan run on Sat 19 Dec. Re-read the target skill's file before sending: its line numbers move.
Fill every `<angle bracket>` from the intake record. Send nothing until `python3 -I scripts/intake_check.py records/<id>.md` passes.
Short names: FD = forest-dressing, BP = blender-to-phone, SP = fungi-species-profile, MB = fungi-mushroom-builder, BH = fungi-bug-hunt (all `NW/.claude/skills/<name>/SKILL.md`, NW = `G/night-run/wt/newgrowth-wood`), LM = `~/.claude/skills/local-materials/SKILL.md`, RC = `~/.claude/skills/blender-render/references/realism-critic.md`, PJ = `B/tools/pair_judge.py`, SH = `B/plans/PLAN-shadow-skill-1219.md`, LIB = `~/YOUR-FOLDER/Field-Photos`.

**When to use:** after T5, for a species with a passing profile. Photos give surface only, never the colour, and only for that species (MB:82).

```
FROM: field-intake record <FI-YYYYMMDD-nn>, route "<route name>"
LUKE'S WORDS: <row>: "<his words, word for word>"
WHAT HE SENT: <file>, sha256 <64 characters>, in LIB at <path>. What it shows: <one line from the record's table>.
CONSENT: texture_source = <said, V<row>: "..." | needs his yes>. art_edit = <said, V<row>: "..." | needs his yes>.

INPUTS: `<species_id>` with a passing profile; `python3 -I "$S/plan.py" <species_id>` (MB:30); `zsh "$S/photo_maps.zsh" <sp> <photo> <licence> "<what it shows>"` (MB:82), with `$S` set to NW's scripts folder.
BASE: none; "No commits or branch switches except the loop's step 4" (MB:20).
HELD: everything stays under the species' art folder; a find reaches the game only through pick-feel `references/new-find.md` (SP:10), which names no switch, so this route names its own hold: `<hold>`.
CHECKS: red-then-green: `zsh "$S/run_heavy.zsh" check-<sp> check.py -- --dir "$A/<sp>" --plan "$A/<sp>/plan.json"` (MB:103) fails before the build -> passes; `smoke.zsh` before keeping a shared-code edit (MB:123).
PICTURE TO LUKE: the two blind critics (MB:109-110); the `PHOTO NEEDED` list "as it is" (MB:34).
```

**Luke-only, in every template:** his yes in words before any picture of the game's is changed or saved (until then this job makes pictures only); the go before any look joins the game line; anything on his phone; taking new photos; naming a species; his field words; any deletion or compression.
