---
name: fable-game-plan
description: "Make a game-development plan for Fungi Forage with Luke's cost-efficient Fable agent tree (V118), have a blind critic score it 0-10 (target 8, floor 7), and improve the skill after every run. Use when Luke or a prompt asks for a plan: a bug-squash plan, a feature or card plan, wave or lane order, a spec before a build, 'plan it with Fable'. Not for building a card (fixcard / fungi-bug-fix), game-mechanics research (game-design), answer pages (grill-session), or a quick answer that needs no cards."
---

# fable-game-plan

Version 0.2, Wed 11 Nov 2026 (V118). Self-improvement follows the repo's `.claude/skills/SELF-IMPROVE.md`, made stricter in step 5.

This whole file is frozen: the improve loop never edits it (see "Never changed by this loop").

## The tree (Luke's image; Fable raised to high by Luke)

```
root / orchestrator   Fable, high       delegates on demand
   explorer           Haiku             finds files
   worker             Opus, medium      reads code closely or drafts one section
   tester             Haiku             runs one command and reports
integrate + verify    Fable, high       writes the plan, checks every claim
   only if stuck      a fresh Fable, high
then: blind critic    Opus, medium      scores the plan (rubric.md)
```

- The image has both Fables at medium. Luke, Wed 11 Nov 15:01: "I think the fable should be in high". So root and integrate run at high; the helpers and the critic are as in the image. The stuck step stays a fresh Fable at high.
- "Split useful work. Don't spawn every role." No helper starts unless the root asks for it by name. Zero helpers is normal.
- In the image the worker edits code. A plan edits no code, so here the worker reads code closely or drafts one plan section.
- The root asks for its helpers once, up front. Fable high starts only when the integrator itself reports stuck.
- At most 5 agents per workflow (board rule): root + up to 2 helpers + integrate + critic. Jobs past the cap are dropped and logged, never silently. More than 2 helpers only when Luke sizes the run: pass `max_delegates` and his exact words in `sized_by`, and copy those words into the METRICS.csv row.
- If Fable high is needed and the 5 places are used, the critic runs after as its own 1-agent workflow (`mode: 'score'`).

## 1. Brief (main session, a few minutes, before anything runs)

Note the start time with `date`. Write two short texts:
- `task`: the ask in Luke's words (quoted), the DECISIONS rows that rule it, what must come out (items, waves, card drafts, open questions with Default, placeholders [p]), and what is off limits.
- `context`: the files to read first, with paths (Luke's source text, DECISIONS-V5.md, the cards, the code folder and branch or commit).

The critic is shown these two texts, so they hold the ask and the sources only: no opinion of the plan, no hint of how the run went, and no pointer to board logs, result files or this skill's folder. They are written once and never changed afterwards; the script refuses a fix or score run whose texts differ (`brief_id`).

## 2. Run the tree (one workflow)

```
Workflow({ scriptPath: "<this folder>/plan-tree.js",
           args: { task, out, context, lessons } })
```

- `out`: where the plan file goes. `lessons`: the "Carry into every run" list from LESSONS.md, pasted as it stands (the script refuses lessons that talk about the critic or the score).
- The rubric is pasted into the critic's prompt by the script, so the critic is never pointed at this folder.
- The script returns `gate`, `score`, the 8 lines, `must_fix`, `top_docks`, the critic's spot-checks, agents per role, dropped helper jobs, `brief_id` and `next`.

## 3. Gate (do what `next` says)

| gate | means | next |
|------|-------|------|
| ready | 8 or more, no line under 7, nothing must-fix | deliver |
| usable | 7 or more, nothing must-fix, but not ready | deliver, with the score and the docks listed for Luke |
| fix | under 7, or anything must-fix (a line under 6, a broken rule, a failed spot-check, the critic's own must-fix list) | one fix round: `mode: 'fix', fix: <must_fix>, brief_id` (integrator + a fresh blind critic) |
| fix, after the fix round | still not through | hand the plan to Luke with the score and the gaps. No second fix round |
| unscored | the critic gave no trusted score, or the agent cap was reached | `mode: 'score', brief_id` (critic only; add `fix_done: true` after a fix round). Once. Unscored again: hand to Luke marked "no score" |
| failed | an agent died | relaunch the same run once (resume keeps what finished); then tell Luke |
| stuck | Fable high could not write a sound plan either | tell Luke why, in plain words |

One fix round per plan, ever. Never lower a mark, never argue with the critic, never re-score to get a better number.

## 4. Deliver

- Put one line under the plan's title: `Critic score X.X / 10 (target 8, floor 7), blind critic, exam <id from check.zsh>, <date>`, plus the docks if the gate was not ready.
- Plain words for Luke at the top; open questions each with a Default; ETAs from measured card times with the basis in one line.
- Mail the MacBook and log it on the board as usual. Note the end time with `date`.

## 5. Improve (every run; main session, about 5 minutes)

A run is one plan, with its fix round if it had one. Its number is the count of `tree` rows in METRICS.csv once its row is added. Do these in order.

1. **Check.** `zsh check.zsh`. If it says a frozen part changed, undo that change before anything else and tell Luke.
2. **Settle the open trial.** If CHANGELOG.md has an entry marked `trial`, this run decides it. Take the earlier marks and cost from the METRICS.csv row of the run that caused the edit, not from memory. Marks are the first critic pass (before any fix round); cost is the whole run, fix round included. Keep the edit only if all three hold:
   - this run's mark on the line the edit aimed at is no lower;
   - this run's cost_usd is no more than 25% higher;
   - this run's score is no lower.
   Otherwise put the old text back (it is saved in the entry), mark the entry `undone`, and note it in LESSONS.md under "Tried, didn't help". If kept, mark it `kept`. An undone edit may be tried again only after the same lesson shows up in two later runs.
3. **Log the run.** `python3 run-cost.py <every workflow run id of this plan> --score <score>`, then add one row to METRICS.csv (rows are only ever added, never changed) and name those run ids in its `result`. If run-cost.py warns about too many critic or integrator runs, say why in the row. `way` is `tree`; `exam` is the id check.zsh prints; `critic_score` and `lines_1-8` (the script's `lines_csv`) are the first critic pass; `score_after_fix` is the fix round's score if there was one; `usd_per_point` is cost_usd over the last score; `minutes` is wall-clock from the two `date` notes.
4. **Write lessons.** One dated block in LESSONS.md: the critic's must-fix items and top docks (one line each), failed spot-checks, dropped helper jobs, the costliest agent, and Luke's corrections word for word (`Luke:`). Lessons say what the plan got wrong and what a good plan needs. Never how to word things for the critic. If the exam itself looks wrong, write that under "For Luke" and leave the exam alone.
5. **At most one edit.** Aim it at the lowest line (ties: the heavier line), or at a Luke correction (that wins). No edit if the lowest line is 8 or more and Luke corrected nothing, and none on a prune run (step 7). Only two places may be edited: the "Carry into every run" list in LESSONS.md, and the wording inside the strings of the editable block in plan-tree.js (builder guidance; no new code there). Log it in CHANGELOG.md as `trial`: date, run number, the line aimed at, the file, old text, new text.
6. **Check again.** `zsh check.zsh` must pass, or undo the edit.
7. **Every 5th run (run 5, 10, 15 ...): prune.** Pruning only shortens: drop carried lessons that are now in the guidance, and merge ones that say the same thing (10 lines at most). It adds no new advice, and it is that run's only edit.
8. Once the skill lives in the repo: commit the edit on the work branch as SELF-IMPROVE.md says. Never on main.

## Never changed by this loop (Luke's OK needed, in his words)

- rubric.md: the 8 lines, their weights, the marks, the spot-check counts, the sums, the gate.
- The 8 / 7 marks, the gate table above, and the one-fix-round rule.
- The tree: each role's model and effort, the 2-helper default, the 5-agent cap.
- The critic's prompt and what it is shown (never the lessons, never the builders' notes).
- The board rules: Pick v3 files locked (V26), prices and chances unchanged (V82), nothing on Luke's phone, never main, plan only.
- This file; plan-tree.js outside its editable block, and the code (not the wording) inside it; check.zsh, selftest.mjs, run-cost.py, FROZEN.sha256; past rows of METRICS.csv and past entries of CHANGELOG.md.

A skill must never make its own exam easier. The improve loop never runs `--refreeze`. When Luke asks for a change to one of these, the session he said it to logs his words as a DECISIONS-V5.md row, makes the change, and runs `zsh check.zsh --refreeze <row> "<his words>"`. The exam id then changes, and every later score line and METRICS row shows the new id, so a changed exam is always visible.

## Files

- `plan-tree.js` the workflow (tree, cap, critic, gate, score sums; one editable block of builder guidance). `rubric.md` the exam; the script carries a word-for-word copy for the critic.
- `check.zsh` free self-check: parse, dry run with fake agents (`selftest.mjs`), frozen fingerprints, no coaching words. `run-cost.py` tokens, list-price dollars and agents per role for a run.
- `LESSONS.md`, `METRICS.csv`, `CHANGELOG.md` the skill's memory. `FROZEN.sha256` fingerprints of the frozen parts; its first 8 characters' worth is the exam id.
