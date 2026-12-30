---
name: new-forest
description: "START HERE for any new forest type in Fungi Forage. The order of work from the first fact to the testers' build, who needs what from whom, the hours our records show, the gates where Luke must see a picture of the running game, and what of the look carries over unchanged. Points to the five other forest skills (forest-floor-facts, forest-floor-build, forest-wood, forest-look, forest-floor-check) and to the locked ones (blender-to-phone, forest-dressing, find-placement, phone-perf, realitykit-world). Use when Luke asks for another forest, when somebody asks how long one takes, or when it is unclear which forest skill comes next. Not for one single fault in a forest that already stands."
---

# new-forest

**DRAFT, NOT LOCKED.** Written Tue 29 Dec 2026 (card W1278) from what was really built in old growth and new growth. Luke reads it in plain words before it is locked (V618, V672).

## Read this first

**No forest was ever built from start to end with these skills.** Old growth and new growth were built first, by many cards, and the skills were written afterwards from the results. What only a second forest type can prove is marked.

Marks behind every step:
- **[DONE HERE: file, section]** = it was built and checked in this game, the proof is there.
- **[ONLY THOUGHT OUT]** = nobody has done it.
- **[OPEN]** = it is being built today (29 Dec, card W1294); the number may change.

Short names, the same in all six skills:

| Name | Is |
|---|---|
| `G` | `/Users/you/YOUR-FOLDER/Mushroom-Game` |
| `B` | `G/handoff/foliage/board`. `DECISIONS-V5.md`, `tasks/`, `RESULT-W....md` and `sheets/` lie there |
| `H` | the hub: `H() { git --git-dir=/Users/you/git/fungi-app.git "$@"; }` |
| `W` | the working copy of your job: `G/night-run/wt/<name>` |
| `S` | your own scratch folder. Never under Desktop: macOS then asks and everything stands still. It can vanish |
| `<id>` | the forest's code in the files: D1S1 = old growth, D1S2 = new growth |
| release branch | today `ls/candidate-9` = version 12 (b0b4653d7). The next one grows on `ls/ground-13` |

A path that begins with `W/` is on `ls/ground-13` unless the text names another branch. **Some tools are NOT on the release branch.** `references/where-tools-live.md` says which, and how to fetch them.

## Rules that bind every forest

1. **Luke puts a forest on, nobody else.** A fourth forest is parked (V489). Old growth first, new growth later, no new type yet (V672). Without a new row of his in `DECISIONS-V5.md`, only the facts card may be filled.
2. **Never a hint toward a mushroom, never anything over one** (V237). Never print, draw, name or save where one can stand.
3. **A species only where a source says it grows** (V41).
4. **Luke says yes to every outside picture, file by file and forest by forest** (V268, V409). Silence is no yes. One picture of one kind of tree dresses only that kind; borrowed bark is fine for now (V306).
5. **Art is never compressed.** In code: `compression: .none`.
6. **All light is painted in; no lamp in the forest** (V44). The one exception is the mushrooms' own light (V552).
7. **A look goes in only after Luke saw it in the running game** (V194). A drawing from the Mac does not count.
8. **No switches in the Menu; what is in is on by itself** (V561). Launch words are for tests only.
9. **Smooth comes before fast loading** (V646).
10. **What cannot be measured is written "not measured".**

## The order

Each step names its skill. "Needs" says what must be there first. Hours are clock time from our logs, with waiting for the shared Mac inside; the full list is in `references/hours.md`.

| # | Step | Skill | Needs | Hours in our records | Mark |
|---|---|---|---|---|---|
| 0 | Luke's word, as a row in the decisions. A card on the board | this one | Luke | - | gate 0 |
| 1 | **Facts card**: trees, what falls, sizes, colours, look-alikes, files | `forest-floor-facts` | 0 for building; the card alone may come before | not measured alone. Research for the first card, with 36 helpers and three reading rounds: 10.4 h | [DONE HERE: `B/tasks/W1269.md`, Sat 26 Dec] |
| 2 | **Which mushrooms**, each with a source, and which have a finished 3D model | `find-placement` (locked), `fungi-species-profile` | 1 | not measured | [DONE HERE for Oregon only] |
| 3 | **Files and photos**: list, licence, Luke's yes for each | `forest-floor-facts`, step 8 | 1 | waits for Luke | gate 1 |
| 4 | **The place on the map**: a stand with its ground heights | `blender-to-phone` (locked), `references/first-forest-file.md` here | 1 | not measured | [DONE HERE for Oregon]; another region [ONLY THOUGHT OUT] |
| 5 | **A kit for each kind of tree and plant**, then the first forest file | `blender-to-phone`, `forest-dressing` (locked) | 1, 3, 4 | kit 65 min + about 40 min a repair round; one pass of the machine 7 to 13 min | [DONE HERE: locked `blender-to-phone/references/oregon-stands.md`, 6 and 7 Nov] |
| 6 | **Three standing places and all places where a mushroom may stand**, then the bent glides | `find-placement`; commands in `references/first-forest-file.md` | 5 | not measured | [DONE HERE] |
| 7 | **The forest's name in the game** | `references/oregon-in-the-code.md` | 5, 6 | not measured | [ONLY THOUGHT OUT] |
| 8 | **First look in the running game**, then Luke | `forest-look` | 6, 7 | not measured | gate 2 |
| 9 | **Bark**: even, right kind, with real dark furrows | `forest-wood` | 8 | small new pictures 0.7 h; deeper bark 4.2 h with timing | [DONE HERE] |
| 10 | **Logs and stumps**, first one golden piece | `forest-wood` | 8 | first log 0.5 h; all 22 of old growth and the stump 4.8 h more; new growth's 10 pieces 3.5 h | [DONE HERE] |
| 11 | **Tree feet**, first one golden foot | `forest-wood` | 9 and 10 | first foot 0.6 h; eleven 2.6 h more; new growth's 14 with joining 6 h | [DONE HERE] |
| 12 | **Ground layers**: the picture and the clumps from modelled pieces | `forest-floor-build` | 10, 11 (they decide what lies round them) | trial, two rounds: 1.1 h. In the game: [OPEN] | [DONE HERE as a trial: `B/RESULT-W1291.md`] |
| 13 | **Loose pieces, then dead leaves and fronds** | `forest-floor-build` | 12: every change of the ground means laying again | shapes 2.6 h with two helpers. First place, tools written on the way: 7.5 h. Two further places and the fuller ground about 2.1 h to the drawing, 8.2 h with all tests | [DONE HERE: old growth, places 1 and 3] |
| 14 | **The light picture and the soft shade, last** | `forest-look` | 10 to 13 must stand still | not measured alone | [DONE HERE for shade; the light picture packed again is OPEN] |
| 15 | **Wind, shelters, light on the mushrooms, falling needles** | `forest-look` | 6, and again after every new plant | mend and proof 1 to 6 min a forest by machine; the work around it was not measured | [DONE HERE] |
| 16 | **All checks**, each planted fault first, by a helper who did not build | `forest-floor-check` | 9 to 15 | sight check in minutes; timing 36 starts a kind about 18 min for one kind pair; whole test set 8.9 h | [DONE HERE] |
| 17 | **Pictures and a film of the running game to Luke** | `forest-look`, last part | 16 | film: not measured alone | gate 3 |
| 18 | **Join, whole test set again on that very version, sign** | board rules, `fungi-game-check` (locked) | Luke's yes | whole set about 8.9 h on one Mac | gate 4 |
| 19 | **Luke's phone** | `forest-floor-check`, part 4 | 18 and his word "phone is free" | not measured for any of the new ground | gate 5 |

**Steps 9 to 14 are the "real layers" work.** For our two forests it took from Sun 27 Dec 09:28 to Tue 29 Dec 09:03, about 48 hours on the clock with two to four helpers, and most tools were written in that time. The tools exist now, so it should be shorter. How much shorter is **not measured**. Steps 4 to 8 for a new region were never timed as a whole. **So there is no honest total for a new forest type.** When Luke asks, say that, and give him the measured parts.

**Can run side by side:** 1 with 2. 9 with 10. Shapes for 13 while 10 and 11 run. **Cannot:** anything laid before the thing under it is final. The order is ground, then loose pieces, then light picture (V667, card W1294).

**One heavy job on a Mac at a time:** `zsh B/tools/macjob.zsh <command>`. The test phone only with the seat: `zsh B/tools/seat.zsh`.

## Gates: where Luke must see something

| Gate | What he gets | What waits |
|---|---|---|
| 0 | the question "shall we start this forest?" | everything but the facts card |
| 1 | ten plain lines from the card, the sheet of files, the colours we chose ourselves | painting |
| 2 | the bare forest in the running game, three standing places | steps 9 to 15 |
| 3 | before and after from the running game, one short film with movement. For each golden piece a sheet earlier, so that a wrong way is stopped after one piece, not after twenty | joining |
| 4 | the finished version with its whole test set | signing |
| 5 | his own phone | nothing, but the speed stop counts from here |

**One golden piece first.** One log, one foot, one trunk, one square of ground, one leaf. He judges that, then the rest is made. This held for every part. [DONE HERE: V640 to V648, V650]

## What carries over, and what is made new

| Part | Carries over unchanged | Made new for each forest |
|---|---|---|
| The look | film look at full strength, haze 1 (clear near, mist only far away), soft edge of the far crowns | the skyline number for each standing place; how strong sunlit ground may get |
| Light | everything is painted in; the mushrooms' own light | the light picture |
| Ground | the way: hundreds of thousands of modelled pieces, seen from above, closed with itself | its needles or leaves, its colours, its share of moss |
| Loose pieces | heaps, sinking, no crossings, shade, limits, all tools | the shapes of its cones, needles and leaves; its amounts |
| Logs and stumps | round body, broken hollow end, moss on the back, needles at the foot, soft shade; the tool | the list of logs; bark picture; saw cut or broken stump |
| Tree feet | roots that dive in, one skin with the trunk; the tool | the list of trees; roots by kind |
| Bark | three steps: even, dark furrows, real plates near by | one picture for each kind of tree |
| Far trees | flat crowns only once in each place, needle outline | the crown pictures |
| Wind and air | one wind for all | shelters and reach picture (by machine); what falls, its colour |
| Speed rules and checks | all of them | the numbers of this forest without its new parts |
| Mushrooms | the pull, the light | kinds, places, glides |

**Only for one forest and therefore not in any step:** its kinds of trees, colours, sizes and amounts. They stand in `forest-floor-facts/forests/<name>.json` and, for what the card has no field for, `<name>-wood-and-look.md` beside it.

## Limits that hold for every forest

| What | Limit | Where it comes from |
|---|---|---|
| Triangles in a forest file | 1,488,000. Keep 24,000 free for the loose floor | both Oregon files stand at it |
| Triangles that new wood adds | 0 net: pay with faces nobody can ever see | `forest-wood` |
| Pictures in the graphics memory | write the measured number down. Old growth 550.9 MB, new growth 581.3 MB. Luke dropped the 12 MB stop for the floor; speed decides (V632) | `B/tasks/W1269.md` |
| Loading | at most 2 s more than before all new parts (V646). Old growth uses 1.2 to 1.3 s | `B/RESULT-W1269.md`, step 14 |
| Pictures a second | at most 1 lost, and the longest hold in the first 3 s not longer | `forest-floor-check` |
| Mushrooms hidden | none newly hidden from where one stands; at most 120 ms in the last 30 % of a glide | `forest-floor-check` |

## First hour

1. `cd B`, run `python3 G/timeline/tools/timeline.py`, unless your card tells you to skip it. Look for Luke's row about this forest. None: only step 1.
2. Read this file and `references/where-tools-live.md`.
3. Check that the tools are still there: `python3 -I plans/skill-drafts/new-forest/scripts/check_paths.py`. It must say 0 missing.
4. Copy `forest-floor-facts/forests/empty.json` and begin with the trees.
5. Write a card in `B/tasks/` for the forest, with this table as its list.

## References

- `references/first-forest-file.md`: steps 2 and 4 to 7, with commands.
- `references/hours.md`: every time we have, and where it was read.
- `references/where-tools-live.md`: which script lies where, and what could vanish.
- `references/oregon-in-the-code.md`: every place in the game that knows only our two forests.
- `references/locked-skills-out-of-date.md`: where the locked skills say something that was found wrong later. **Read it before you follow a locked skill.**

## Before it can be locked

1. Luke has read the page in plain words and said yes.
2. A helper who never saw this work can say from it what to do first.
3. The [OPEN] numbers of card W1294 are filled in.
4. It gets its own `check.zsh`, frozen list, lessons and change log (locked file SELF-IMPROVE.md).
5. Steps 4 to 8 for another region stay [ONLY THOUGHT OUT] until a second forest type is really built. That is no reason not to lock; it is a reason to say it.
