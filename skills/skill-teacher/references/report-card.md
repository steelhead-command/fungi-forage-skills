# The report card

One short card for each student, at most 40 lines. It is a card, not a diary: a new result row pushes the oldest one out.

## Where it lives

One rule: a folder `_lessons` inside the skills folder that holds the student, **beside** the student and never inside it. So a finished skill stays untouched, and a copy for a test does not carry its own marks along.

| The student is | Skills folder | May its recipe be changed? |
|---|---|---|
| A project's own skill | `<project>/.claude/skills/` | Yes, by the rules in SKILL.md |
| A draft kept elsewhere | The folder that holds the draft's folder | Yes, by the rules in SKILL.md |
| A personal skill | `~/.claude/skills/` | Yes, by the rules in SKILL.md |
| A plugin skill, a built-in one, or one under `~/.claude/skills/synced/` | Use `~/.claude/skills/` | **Never in place**: an update would wipe it out |

In `_lessons`:
- `cards/<skill>.md`: the card. Plugin skills: `cards/<plugin>--<skill>.md`.
- `<skill>-<YYYY-MM-DD>/`: one lesson, with `proof.md`, `old/`, `new/`, `A/`, `B/`, `judge/`, `key.txt`. In the copies, rename `SKILL.md` to `RECIPE.md`, so that no copy is taken for a real skill; name it back when it goes in. Big pictures and films stay where they are: write down their paths.

If the project is under git, follow its rules for branches and saving. If not, `old/` is the only way back.

**A skill that may not be edited in place** gets its lesson one of two ways, both with Luke's yes: a few lines in the project's rules ("when you use X, do Y instead of Z"), or a small personal skill that names X and holds only the differences. The test then compares X alone with X plus those lines.

## The card (copy this)

```markdown
# <skill>: report card
Status: DRAFT | FINISHED      Lives in: <folder>      Lines: <n>
Open: nothing | LESSON WAITING: <folder> | PROPOSED, NOT TESTED: <one line> | WAITING FOR LUKE: <one line>

**What it is for:** <one sentence a stranger understands>
**Protected:** <rules no lesson may touch, or where they stand>

**ONE goal now:** <what the skill should become good at> (since <date>)
**Measured by:** <a count, a time, or a yes/no question for a separate judge>
**Reached when:** <the mark>, in two real jobs in a row

## Last three results (newest first)
| Date | Job | Goal measure | Minutes | Extra rounds | Luke's words, or "none" | Proof |
|---|---|---|---|---|---|---|

## Last recap
- Went well: <proof>
- Did not: <proof>
- Can it be better: <yes or no>
- How: <one line>

## What got better
- <date>: <what it can do now> (test: <result>; on trial | confirmed by <job>); lines <before> -> <after>

## Tried and taken out
- <date>: <the change>, because <what the test or the job showed>

## Hints (seen once, not a rule)
- <date>: <what>, <proof>, <from another skill: which>
```

## Choosing the goal

- It fits this one skill. A looks skill: "a judge cannot tell the result from the reference". A test skill: "no false alarms". A research skill: "every claim has a source that was opened". A writing helper: "Luke changes nothing the skill should have caught". A workflow: "no step waits for a person overnight".
- Start from what Luke complained about last. No complaint: what cost the most extra rounds. Neither: "a fresh helper gets the same result without asking anything".
- It can be measured from proof that the job leaves behind anyway.
- Goal reached: move it to "What got better" and choose the next one from Hints. No next one: write "keeps its level" and give only recaps.

Hints: at most 8. One that has not come back in ten jobs goes out.
