# T5: a job for fungi-species-profile (a mushroom Luke has named)

Template T5 of field-intake (v0, Sat 19 Dec 2026, W1070). Source: `B/plans/PLAN-field-intake-1219.md` part 3; every quoted line was re-read by the plan run on Sat 19 Dec. Re-read the target skill's file before sending: its line numbers move.
Fill every `<angle bracket>` from the intake record. Send nothing until `python3 -I scripts/intake_check.py records/<id>.md` passes.
Short names: FD = forest-dressing, BP = blender-to-phone, SP = fungi-species-profile, MB = fungi-mushroom-builder, BH = fungi-bug-hunt (all `NW/.claude/skills/<name>/SKILL.md`, NW = `G/night-run/wt/newgrowth-wood`), LM = `~/.claude/skills/local-materials/SKILL.md`, RC = `~/.claude/skills/blender-render/references/realism-critic.md`, PJ = `B/tools/pair_judge.py`, SH = `B/plans/PLAN-shadow-skill-1219.md`, LIB = `~/YOUR-FOLDER/Field-Photos`.

**When to use:** only when Luke has named the species, in his words, with its row. An unnamed cap stays unnamed (refusal 2).

```
FROM: field-intake record <FI-YYYYMMDD-nn>, route "<route name>"
LUKE'S WORDS: <row>: "<his words, word for word>"
WHAT HE SENT: <file>, sha256 <64 characters>, in LIB at <path>. What it shows: <one line from the record's table>.
CONSENT: texture_source = <said, V<row>: "..." | needs his yes>. art_edit = <said, V<row>: "..." | needs his yes>.

INPUTS: the species id from `app/Content/species.json` and the body shape (SP:12, SP:37): `<id>`, `<body_shape>`; `new_profile.py <id> <body_shape>` (SP:18); `sample_hex.py <photo> x0 y0 x1 y1` (SP:21); Luke's field words verbatim as `luke_field` (SP:30): `<his words>`; his own photos as class `texture` (SP:32). Scripts are run from `NW/.claude/skills/fungi-species-profile/scripts/` (SP:14's path has none on this Mac). `find_photos.py` (SP:19) and `fetch_refs.py` fetch from the web: only on a card that allows downloads, never on the mini.
BASE: none; "No commits unless the run's plan says so" (SP:33).
HELD: it makes a profile, not game art.
CHECKS: red-then-green: `validate_profile.py <id>` fails before the profile exists -> passes, "exit 1 on any FAIL" (SP:24); `check_quotes.py <id> [--write]` (SP:22).
PICTURE TO LUKE: the plain report and the "Photos I need" list, 8 or fewer (SP:53, SP:57).
```

**Luke-only, in every template:** his yes in words before any picture of the game's is changed or saved (until then this job makes pictures only); the go before any look joins the game line; anything on his phone; taking new photos; naming a species; his field words; any deletion or compression.
