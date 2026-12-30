# T3: a job for blender-to-phone (a full bake, or one picture swapped inside a shipped forest file)

Template T3 of field-intake (v0, Sat 19 Dec 2026, W1070). Source: `B/plans/PLAN-field-intake-1219.md` part 3; every quoted line was re-read by the plan run on Sat 19 Dec. Re-read the target skill's file before sending: its line numbers move.
Fill every `<angle bracket>` from the intake record. Send nothing until `python3 -I scripts/intake_check.py records/<id>.md` passes.
Short names: FD = forest-dressing, BP = blender-to-phone, SP = fungi-species-profile, MB = fungi-mushroom-builder, BH = fungi-bug-hunt (all `NW/.claude/skills/<name>/SKILL.md`, NW = `G/night-run/wt/newgrowth-wood`), LM = `~/.claude/skills/local-materials/SKILL.md`, RC = `~/.claude/skills/blender-render/references/realism-critic.md`, PJ = `B/tools/pair_judge.py`, SH = `B/plans/PLAN-shadow-skill-1219.md`, LIB = `~/YOUR-FOLDER/Field-Photos`.

**When to use:** the road's own jobs. Look stage (before his yes to the art edit): stills drawn in memory, nothing saved. Save stage: only when `consent.art_edit` reads "said" (refusal 8).

```
FROM: field-intake record <FI-YYYYMMDD-nn>, route "<route name>"
LUKE'S WORDS: <row>: "<his words, word for word>"
WHAT HE SENT: <file>, sha256 <64 characters>, in LIB at <path>. What it shows: <one line from the record's table>.
CONSENT: texture_source = <said, V<row>: "..." | needs his yes>. art_edit = <said, V<row>: "..." | needs his yes>.

INPUTS: for a full bake, `zsh Art/maps/oregon/stands/tools/make_stand.zsh <stand id>` (BP:25). For a picture swapped inside a shipped forest file: `NW/Art/maps/oregon/stands/w1059/repack_usdz.py`, "usage: repack_usdz.py in.usdz out.usdz [arcname=newfile ...] (no replacement = must give a byte-identical copy)"; a picture is named by its path inside the forest file, `0/<picture name>`. The reference still for brightness (BP:35): `<still>`. Budgets 1.5 M triangles and 600 MB, both "placeholders, not phone limits" (BP:19). Stage: `<look stage | save stage>`.
BASE: Base: `origin/ls/v5-demo` at `<sha from git rev-parse origin/ls/v5-demo, read at the start>`. New branch `ls/<job>` [p]. Never main. Never commit to `ls/v5-demo`. Never branch from the local name `ls/v5-demo`.
HELD: before his yes to the change: stills drawn in memory and nothing saved (the road, step 6). After it: a held delivery folder with SHA256SUMS when one file is swapped; a Settings row left out of Beta and Release when a whole set comes in (BP:52-53, BP:61).
CHECKS: red-then-green: `<photo_match.py numbers today>` -> colour distance 10 or less on each patch [p]. Plus `python3 handoff/v5/board/contracts/check_scene.py <scene json> [map.json]` (BP:42; the script is at `G/handoff/v5/board/contracts/`, not in NW); no black objects (BP:43); sha256 list (BP:45); game picture equal to the Blender picture by number (BP:57). Versions (T11): a look round makes 2 or 3 rough versions, each differing in one named way, under a time cap; fill T11's VERSIONS block on the card; `python3 -I scripts/versions_check.py <the card>` prints GREEN before the card is filed.
PICTURE TO LUKE: stills from every viewpoint and a before/after sheet at the same cameras (BP:44); for the road: his frame | game today | game after (`side_by_side.py`). Versions (T11), look stage only: one sheet, game today | the versions, same cameras; Luke picks; only the winner is finished (the save stage runs on the winner alone); a fresh re-check card (a critic that never saw the round, the finished winner against TODAY).
```

**Luke-only, in every template:** his yes in words before any picture of the game's is changed or saved (until then this job makes pictures only); the go before any look joins the game line; anything on his phone; taking new photos; naming a species; his field words; any deletion or compression.

**Luke-only as well:** dropping "never compress" (BP:102).
