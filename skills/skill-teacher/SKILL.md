---
name: skill-teacher
description: "Teaches other skills to get better, one small proven change at a time. Use at the END of any job that used a skill (a render, a test run, a piece of research, writing help, a workflow), as the last step before the job is called done, and when Luke says \"teach this skill\", \"recap audit\", \"what went well\" or \"skill check\". Collects proof, asks what went well, what did not and why, tests the old recipe against the new one with a blind judge, keeps or undoes, and updates the skill's report card. Not for writing a new skill from nothing (skill-creator)."
---

# skill-teacher

**FINISHED.** Version 1, 30 Dec 2026, for all of Fungi Forage with Luke's yes (V703). This folder, Mushroom-Game/.claude/skills/skill-teacher, is its one home; report cards and lessons: Mushroom-Game/.claude/skills/_lessons. Old against new has not been tried on a real job yet.

The **student** is the skill that was used. The **recipe** is its text. The **job** is the run that just ended. The **lesson** is what you do here. A good recipe gives a high-quality result, gives it again to a helper who has never seen it, and takes less time and fewer extra rounds. Each student has its own report card with ONE goal.

Luke owns the skills: not a coder. Speak to him in plain words about what a skill now does, not about files.

## Before you start

1. **Did you take part?** You did if you made, mended or scored any part of the job, or wrote the student. Handing the job to a helper without shaping it is not taking part.
   - Took no part: you are the teacher, go on.
   - Took part: do only the two-minute recap, facts without grades. If a full lesson is due, save `proof.md` (step 1), write `LESSON WAITING: <folder>` on the card and tell Luke in one line: "Say 'teach <skill>' in a new session." The job itself is not held up.
2. **Read the student's own rules.** List every line in it, and in its project's rules, that says never, must, locked, pass mark, or quotes Luke. Those lines are protected. If the project has its own way of improving skills (for example a `SELF-IMPROVE.md` beside the skills), use its logs as proof and follow it too; where the two differ, the stricter one wins.
3. **Open the report card**, or make it from [references/report-card.md](references/report-card.md), which also says where cards and lesson folders live and what to do with plugin skills.

Several skills in one job: recap each in one line; give a full lesson only to the one that cost the most.

## Which size

Give the **full lesson** if at least one of these is true. Otherwise give the **two-minute recap**.

- Luke sent the result back, or said something in it is not good.
- The job needed 2 or more extra rounds, or over 1.5 times its planned time.
- A safety rule or a rule of Luke's was broken.
- The same hint is already on the card (this is the second time).
- The result is handed in, presented or released, or Luke or the plan calls the job important.
- Luke asked for a lesson.

If a usage limit is known and 80 % or more is used: recap now, and write `LESSON WAITING` on the card.

## The two-minute recap (no helpers, about 5 tool calls)

1. Look at the result itself, not only at the report about it.
2. Write four lines on the card, each with its proof (a path, a number or a quote): what went well, what did not, can it be better, how.
3. Add a result row. Put anything new under Hints. Leave the recipe alone.

Done when the card has the four lines and the row.

## The full lesson

Make the lesson folder first (its place is in the report-card page).

### 1. Collect proof -> `proof.md`
In this order, so that the maker's story does not colour your eyes:
1. **The result, before any report.** First list the ways the user meets it (near, far, moving; first page, last page) and the parts it is made of (each surface, section or step). Judge every part in every way it is met, one line each: good, weak or NOT SHOWN. NOT SHOWN is a fault of its own; look for the nearest older proof and say how old it is. Looks: open every final picture at full size, next to the reference; if there is none, against Luke's own words for the aim. Text: read all of it. Numbers and claims: check at least three at the source. Tests: read the raw output. Workflows: compare what was asked with what was delivered.
2. Write the three best and the three worst things you see, before reading on. Name the part each one is about, never only "the whole".
3. **The run:** start and end time, number of extra rounds, helpers used, where it got stuck.
4. **Luke's own words**, copied exactly, with the date.
5. **The recipe version the job really used**, and whether the helper opened it. Was the recipe written or rewritten from this very job? Then say so: the lesson is about what it would tell the next helper.

Only now read the maker's report, and mark each of its claims seen, not seen or wrong. What you cannot find is written as "not known". Done when every line has a path, a number or a quote.

### 2. Four questions
What went well (it must survive the change)? What did not? Can it be better? How? Then choose the ONE fault to teach: a broken safety rule first, then what Luke named, then what is furthest from the card's goal. If the worst fault lies outside the goal, change the goal on the card first. The other faults go under Hints. NOT SHOWN goes before a weak part you can see when that same view would have shown the weak part; then teach the view, and name the weak part to whoever runs the job. Luke's yes to a result is about what they were shown: a part they never saw is still open.

If nothing needs to change: say so, fill in the card, stop. That is a good lesson.

### 3. Find the cause
Find the line in the recipe that covers this fault and copy it. Then find the place in the run where the helper met it.

| What you find | Cause | Cure |
|---|---|---|
| The line was followed and the result is still bad | Wrong | Replace the line; the old one goes out |
| Followed in a way it was not meant, or the helper had to guess | Unclear | Rewrite that same line: a number, an example, a sign of done |
| No line covers it (look in the sister skills too: if one has the rule, point to it) | Missing | One step or one check, at the point where it is needed |
| The line is clear and was not followed | Not followed | Seldom more text: see below |
| Bad brief, tool, input or a usage stop | Not the recipe | Leave the recipe alone; tell whoever runs the job |

**Not followed: ask why, and cure that.** Skill never opened: its description lacks the words of the job. Buried: move it up, or cut what is around it. Skipped in a hurry: make it a field that must be filled in, or a script that stops the job. Two lines disagree: remove one. Too costly: make a cheaper check. Saying the same thing louder is not a cure.

Done when you can write: "The fault is X, the recipe says 'Y' (or nothing), the run shows Z, so the cause is C." If two causes fit equally, write both under Hints and stop here.

### 4. Make one small change -> `new/`
- Copy the student's whole folder twice into the lesson folder, as `old/` and `new/`, rename `SKILL.md` to `RECIPE.md` in both, and change only `new/`.
- One change cures one fault. It may touch several lines, also on two pages, if they serve that one cure.
- Match the form to the fault: wrong shape, say what the result IS, part by part; something left out, a required field; depends on the case, "if you see X, do Y"; a rule skipped under pressure, a firm rule with its reason.
- Write it for the next hundred jobs. Names and numbers from this one job stay out, unless they are the example.
- Add and cut: look in the same part for what the change makes needless. Note the line count before and after. If a recipe grows two lessons in a row, the next lesson only cuts.
- **Is the lessons list over 10 entries?** Then sorting it is this lesson's change: each entry becomes part of a step, moves to a page of its own, or goes.
- Check the changed part with [references/recipe-quality.md](references/recipe-quality.md).

**Hint or rule?** One case is a hint, and it stays on the card. It becomes a rule in the recipe when it has happened twice, or when it wins the test below. A safety rule, and a rule Luke states ("from now on..."), count at once; Luke's words are copied exactly, and the test is skipped: go to step 7. Every other change is tested, also one that has happened twice.

### 5. Test old against new (3 helpers, medium effort)
Follow [references/old-against-new.md](references/old-against-new.md): one small task, the questions written before any run, two fresh helpers with the old and the new recipe, one judge who does not know which is which.

No fresh helpers to be had? The change stays a proposal: the card says `PROPOSED, NOT TESTED`, and it goes no further than step 7's ask.

### 6. Keep or undo
| Judge | Then |
|---|---|
| New is better, and nothing that went well got worse | Keep |
| No difference, and the change mainly cuts | Keep |
| No difference, and the change adds | Undo: the old one could do it already |
| Old is better, or something good was lost | Undo |

One test per lesson; a second idea is for the next lesson. An undone change goes on the card under "Tried and taken out", so nobody tries it again. A kept change is **on trial** until the next real job confirms it (paper tests too); if that job shows the fault again, take the change out.

### 7. Ask, put in, pass on
**Needs Luke's yes:** every change to a finished skill. A skill counts as finished unless it is marked DRAFT. A draft may be changed after a won test; tell Luke afterwards. Typos and dead links that change no meaning go in without asking (Luke, 30 Dec 2026: "Yeah"); note them on the card.

Luke gets three lines in plain chat, no file names:
> **What changes:** every number in the summary is now looked up again on its page before you get it.
> **Why:** in two jobs a number was right in the notes and wrong in the summary.
> **Proof:** a judge who did not know which was which chose the new one, 4 of 5 points against 2.

If it was not tested, the third line says so: "**Proof:** seen in one job, not tested yet."

Then: "My advice: yes. Say 'yes', 'no' or 'show me'." Until the yes, the new version waits in the lesson folder, the card says `WAITING FOR LUKE`, and work goes on with the old one. After the yes, put it in, open the skill once to see that it reads and its links work, and keep `old/`.

**Pass it on:** search the other skills for the same step or the same gap. Name them in the same ask, so that one yes covers all; each gets the lesson in its own words. If the rule belongs to all of them, put it in one shared place they point to. A safety lesson is asked for the same day, and until the yes it goes into the brief of every new job.

Close the lesson: the card is filled in, and Luke has one line on what the skill can do now that it could not do before.

## What the teacher never does
- Grade its own work, or a job or skill it helped make. Its own card is filled in by somebody else.
- Praise or blame without proof. "Went well" needs a path, a number or a quote too.
- Make a skill longer for the sake of it.
- Weaken a safety rule, a pass mark or a rule Luke has set, even if a test would be won that way.
- Change a finished skill without Luke's yes, or a plugin skill in its own folder at all.
- Throw an old version away.
- Break the student's own rules in the test. If a skill guards the owner's own voice, no helper writes or rewrites the owner's sentences: test its questions and checks on a copy or an invented text, and the owner alone judges voice. If a skill answers only from sources, every fact in the test has its page, opened and read.

## What it costs, and when to stop
- Recap: no helpers. Full lesson: at most 3 helpers (old, new, judge), medium effort, one round. Higher effort only when Luke asks.
- Stop when nothing needs to change, the cause stays unclear, the usage limit is near, or no fresh helpers can be started. In the last case (also when you are a helper yourself and may not start others) the change stays a proposal, marked "not tested".
- **Once a month** somebody who gave no lessons reads all cards: did the kept changes save time, save rounds or raise quality? Fewer than half confirmed by a real job: give fewer and better chosen lessons, and teach the teacher first.
