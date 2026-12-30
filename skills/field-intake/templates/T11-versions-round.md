# T11: a look round with several versions (2 or 3 rough versions, Luke picks, only the winner is finished)

Template T11 of field-intake (Sun 20 Dec 2026, W1143). Made for V401, Luke: "Let's look at more varied results for several versions." Source: `B/plans/PLAN-pipeline-upgrade-1220.md` part 3, workstream 2; the reason is `references/capture-facts.md` fact 5. Every number, card number and name marked [p] is a placeholder.
Fill every `<angle bracket>` from the intake record. Send nothing until `python3 -I scripts/intake_check.py records/<id>.md` passes and `python3 -I scripts/versions_check.py <the card>` prints GREEN.

**When to use:** every look round, whichever skill does the work. T11 goes on top of that skill's own template (T1 to T4, T10): the skill's template says how the pictures are made, T11 says how many versions, who picks and what happens to the winner. Not for a job that makes no new look (a record, a measurement, a shot ask), and not for the card that finishes a winner Luke has already picked.

## The rule (seven lines)

1. A look round makes 2 or 3 rough versions. Each differs from the others in one named way.
2. Rough means pictures only, with a time cap of 45 min a version [p]. No delivery folder, no game file.
3. A pair judge among them is logged. It never picks.
4. Luke picks from one sheet: TODAY and the versions, same views.
5. Only the winner is finished.
6. A fresh critic that never saw the round checks the finished winner against TODAY, side by side.
7. His pick is added to the critic label set as pairs: the winner over each loser.

## The block to fill in

```
FROM: field-intake record <FI-YYYYMMDD-nn>, route "<route name>"
LUKE'S WORDS: <row>: "<his words, word for word>"
WHAT HE SENT: <file>, sha256 <64 characters>, in LIB at <path>. What it shows: <one line from the record's table>.
CONSENT: texture_source = <said, V<row>: "..." | needs his yes>. art_edit = <said, V<row>: "..." | needs his yes>.

VERSIONS (2 or 3; one line each; each differs in one named way):
- Version <name>: <what it is, in a few words>. differs in: <one named way>
- Version <name>: <what it is, in a few words>. differs in: <one named way>
- Version <name>: <what it is, in a few words>. differs in: <one named way>

INPUTS: the target skill's own inputs, from its template `<T1 | T2 | T3 | T4 | T10>`; the views every version is drawn at: `<views>`.
BASE: as the target skill's template says. Every version starts from the same frozen input, named by its sha256.
HELD: rough = pictures only. Time cap: `<45 min a version [p]>`. No delivery folder, no game file. A version over its cap is shown as it stands and the sheet says so.
CHECKS: red-then-green: `versions_check.py <this card>` RED before the versions are written -> GREEN. Then the target skill's own checks on each version. A pair judge among the versions and TODAY is logged; it never picks.
PICTURE TO LUKE: one sheet, TODAY | <the versions>, same views, a phone cut; under each version its one "differs in" line. Luke picks (pick card `<W....>`). Only the winner is finished (finishing card `<W....>`). Fresh re-check card `<W....>`: a critic that never saw the round checks the finished winner against TODAY, side by side. His pick goes into the critic label set as pairs: the winner over each loser.
```

**Luke-only, in every template:** his yes in words before any picture of the game's is changed or saved (until then this job makes pictures only); the go before any look joins the game line; anything on his phone; taking new photos; naming a species; his field words; any deletion or compression.

**Luke-only as well:** the pick. A pick is a pick of what to finish; it is not the go for the game. If he does not pick, nothing is finished and the versions stay held.

## Worked example: the ground test (W1149)

Filled from `B/plans/PLAN-pipeline-upgrade-1220.md` part 6, the drafts of W1149, W1150, W1151 and W1161. All card numbers are the plan's [p]. This is the block `versions_check.py --example` reads.

```example
FROM: plan PLAN-pipeline-upgrade-1220, workstream 3 (no intake record: the ask came in words, with no media)
LUKE'S WORDS: V401: "We need to rebuild the ground." and "Let's look at more varied results for several versions."
WHAT HE SENT: nothing new. The versions use only the game's own pictures (old growth's moss and litter tiles and its floor light picture).
CONSENT: texture_source = not needed (no photo of his is cut). art_edit = needs his yes (no forest file and no picture of the game's is changed; the look joins only on his go, W1154 [p]).

VERSIONS (three; each differs in one named way):
- Version A: the soft mask alone. differs in: the moss edge is a plain soft mask
- Version B: the mask sharpened by the moss picture's own pattern. differs in: the moss thins out tuft by tuft along the edge
- Version C: as B, with a moss tint and a litter tint and the light made grey inside the patch. differs in: the colour sits in the moss and litter themselves, not in the light

INPUTS: old growth D1S1's forest file on the game line, read only; the views: view 2 turn 2 standing, 45 cm low at the moss edge, and one find's close view.
BASE: its own worktree and branch `ls/ground-blend-test` [p]; never main, never `ls/v5-demo` itself. All three versions sit behind one switch, off by default.
HELD: a test patch near view 2, not a look of the game. No delivery folder, no forest file changed, the three locked files unchanged. Time cap: 4 h 15 for the whole card, all three versions and their proofs together (W1149's slot [p]). The rule's 45 min a version is for rounds that make pictures only; this round also writes the switch, so its cap is the card's slot. With the switch off the game draws as today, dot for dot.
CHECKS: red-then-green: the unit test "the near floor uses the ground blend when the switch is on, and today's look when it is off". Red today: no blend look exists. Green: as W1149's Done when. A pair judge among A, B, C and TODAY is logged; it never picks.
PICTURE TO LUKE: one sheet from the real game in the Simulator, `B/sheets/W1149/W1149-ground.jpg`: TODAY | A | B | C, same poses, with a phone cut; it says it is a test patch and names the one way each version differs. Luke picks A, B, C or none (pick card W1150), by Tue 22 Dec 20:00. Only the winner is finished (finishing cards W1161, then W1152 to W1155 in the next cycle). Fresh re-check card W1151: three judges that never saw the round check the picked version against TODAY at the three poses, side by side, order swapped. His pick goes into the critic label set as pairs: the winner over each version he did not pick.
```

**Where the example bends the rule, said plainly.** Rule 2 says pictures only. W1149 writes game code behind a switch that is off by default, because a ground look can only be judged in the real game (V290). It still makes no delivery folder and changes no forest file. The 45 min cap [p] has not been tried on any round yet.
