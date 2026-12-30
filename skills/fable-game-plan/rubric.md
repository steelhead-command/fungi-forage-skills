# Plan rubric (the blind critic's exam)

Luke's file from v0.2 on: the improve loop never edits it (see SKILL.md, "Never changed by this loop").

## The 8 lines (each scored 0-10)

| # | Line | Weight | 10 looks like |
|---|------|--------|---------------|
| 1 | Luke's words | 2 | Every item quotes the bug, ask or DECISIONS row it serves, word for word. Every item in the ask is answered, or listed as left out with the reason. Nothing he didn't ask for slips in. |
| 2 | True to the code | 2 | Every claim about what the game does now (a bug's cause, what is already built, what is missing) names file + function and is marked verified (read in code) or GUESS with the first step that checks it. GUESS is only for what reading cannot settle: a GUESS that one file read would settle is a miss. |
| 3 | Proof | 1.5 | Each card names the test that is red before and green after, and what needs Luke's eye (side-by-side) instead of a test. |
| 4 | Order and lanes | 1 | Waves and lanes respect what depends on what, one code folder at a time, Xcode vs Blender lanes, and say what reaches the phone after each wave. |
| 5 | Measured ETAs | 1 | Hours come from measured card times on the board, with the basis in one line, checked against the plan's dates. |
| 6 | Rules kept | 1.5 | Plan only (no code edit, merge or phone step done by the planner); no price or chance change (V82) and new numbers marked [p]; Pick v3 files locked (V26); nothing on the phone; never main; Luke-only items left to Luke. |
| 7 | Plain words | 1 | The top section reads for a non-coder: short sentences, behaviour not code, results first. |
| 8 | Ready to file | 1 | Card drafts have owner, lane, branch, needs, Do, Done when. Open questions each carry a Default. A Placeholders section lists every [p]. |

## The marks (same for every line)

| Mark | Means |
|------|-------|
| 10 | The "10 looks like" text is fully true. Nothing to add. |
| 8 | Ready to file with no edits. Only nit-size gaps. |
| 6 | Usable after small edits a manager could make in minutes. |
| 4 | Real gaps: a card built from this would likely go wrong or stall. |
| 2 | Mostly missing or wrong. |
| 0 | Absent. |

Odd marks sit between. Start from what is missing, not from 10. When unsure between two marks, give the lower. Every line is always scored; there is no "does not apply".

## Spot-checks (before scoring)

The critic picks them itself, spread over different items, and includes the claim the plan leans on most:
- at least 3 "verified" causes or code facts, checked against the code (read only);
- at least 2 quotes, checked word for word against the board file cited.

What the plan says about itself ("verified", "checked") is a claim to test, not evidence. A check that ends "cannot check" does not count; the critic makes another. A file or function the plan names that is not there is a failed check. With too few counted checks there is no score, and the critic runs again. (A plan with fewer claims or quotes than that has all of them checked. If few claims are marked verified, the critic checks GUESS claims against the code instead. A plan with no claims about the game and no quotes cannot be scored.)

The critic also lists **must-fix**: every gap that would make a card built from the plan go wrong or stall. Docks are smaller: things that cost marks but would not break a card.

## The sums (done by the script, not by the critic)

- Score = sum(mark x weight) / 11, cut to one decimal. Never rounded up (7.96 is 7.9).
- Fewer than half the claims about the game marked verified (the rest GUESS): line 2 is 6 at most.
- A "verified" claim that fails its spot-check: line 2 is 5 at most.
- A quote that fails its spot-check: line 1 is 5 at most.
- Any broken board rule: line 6 is 3 at most, and the score is 6.9 at most. A plan that breaks a rule cannot pass.

## The gate

- **Target 8, floor 7.**
- **ready**: score 8 or more, no line under 7, and nothing in must-fix. This is the only gate that means "file it with no edits".
- **usable**: score 7 or more and nothing in must-fix, but not ready. It goes to Luke with the score and the docks listed.
- **fix**: score under 7, or anything in must-fix. One fix round, then it goes to Luke with the score and the gaps.
- must-fix = any line under 6, any broken rule, any failed spot-check, and everything on the critic's own must-fix list.

Cost is not scored here. It is tracked in METRICS.csv, so a cheap plan can never buy a pass.
