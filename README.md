# Fungi Forage skills

Twenty-nine [Claude Code](https://claude.com/claude-code) skills used to build **Fungi Forage**, an iPhone game about finding and naming mushrooms in the forests of Oregon, made by [Thundergrouse](https://thundergrouse.com).

A skill is a written recipe that teaches Claude Code to do one job well. Some come with small helper scripts.

## Use one

1. Press **Code**, then **Download ZIP**, and open the download.
2. Copy the skill's folder from `skills` into `.claude/skills` in your project, or into `~/.claude/skills` to have it everywhere.
3. Start Claude Code and describe the job, or type `/` and the skill's name.

## Before you start

- They were written for one game on one Mac. Change folder names, app names and placeholders such as `YOUR-SIMULATOR-ID` to your own.
- Some mention files, photos and notes that are not here, because they belong to the game or to someone else.
- Short labels such as S1 or V19 point to the game's own source and decision lists.
- Read a skill and its scripts before you run them.
- **Draft** means it is still being tested.

## The skills

### Planning and learning

| Skill | What it does |
|---|---|
| [fable-game-plan](skills/fable-game-plan)  | Writes a plan for a feature or a round of fixes. A critic who has not seen the work scores it out of ten, and it is rewritten until it passes. |
| [game-design](skills/game-design)  | Studies how other games work, turns that into proposals, and has skeptics test each one before anything is built. |
| [grill-session](skills/grill-session)  | Makes a question page for a phone, with pictures, Yes and No buttons and a box to dictate into. The answers copy out in one tap. |
| [field-intake](skills/field-intake) *(Draft)* | Takes photos and videos from the forest, writes down what each shows and what it may be used for, and passes it to the right skill. |
| [skill-teacher](skills/skill-teacher)  | Runs after a job. It tests the old recipe against one small change with a blind judge, then keeps the change or undoes it. |

### Mushrooms

| Skill | What it does |
|---|---|
| [fungi-species-profile](skills/fungi-species-profile)  | Collects the cap, gills, stem and colours of one species, with a source behind every number. |
| [fungi-mushroom-builder](skills/fungi-mushroom-builder)  | Turns that profile into a 3D mushroom for the phone, then measures the model against the real thing. |
| [break-line](skills/break-line)  | Splits a mushroom into the part that comes away in your hand and the torn piece left behind, with a natural tear. |
| [find-placement](skills/find-placement)  | Puts mushrooms where they really grow: moss, litter, stumps, logs or the foot of the right tree. |
| [splat-forest](skills/splat-forest)  | Trains a 3D capture (a Gaussian splat) from many rendered views, for looking at one specimen up close. |

### Forests

| Skill | What it does |
|---|---|
| [new-forest](skills/new-forest) *(Draft)* | The place to start. The order of work for a new forest, from the first fact to the testers, with the points where a person must look. |
| [forest-floor-facts](skills/forest-floor-facts) *(Draft)* | Finds what lies on a real forest floor: which trees, what falls from them, true sizes and how much per square metre. |
| [forest-floor-build](skills/forest-floor-build) *(Draft)* | Builds that floor from modelled needles, twigs, cones, bark and leaves, laid in heaps the way they fall. |
| [forest-floor-check](skills/forest-floor-check) *(Draft)* | Has someone who did not build the floor judge it. It must first catch three floors spoiled on purpose. |
| [forest-dressing](skills/forest-dressing)  | Adds varied trees, logs, ferns and streams, so a place invites a search and hides things fairly. |
| [forest-light](skills/forest-light) *(Draft)* | Finds colours the game would throw away, and holds a picture from the game against the Blender original. |
| [ground-shadows](skills/ground-shadows) *(Draft)* | Measures whether logs, rocks and trunks sit on the ground, then paints the soft shade that stops them floating. |
| [forest-ambience](skills/forest-ambience)  | Makes wind, bird and creek loops with no audible join, at one set loudness. |
| [blender-to-phone](skills/blender-to-phone)  | Turns a heavy Blender forest into one an iPhone can run: fewer triangles, plant cards and baked light. |
| [fungi-forest-stand](skills/fungi-forest-stand) *(Older method)* | Builds one forest scene in Blender from photos and a tree kit. |

### How it plays and looks

| Skill | What it does |
|---|---|
| [pick-feel](skills/pick-feel)  | The full recipe for the pull. One tension number drives the stretch, shake, sound and buzz until the mushroom pops free. |
| [realitykit-world](skills/realitykit-world)  | Builds a 3D place you can look around in on an iPhone with Apple's RealityKit, and tests it by touch. |
| [ui-style](skills/ui-style)  | The colours, type and paper-and-wood look of every screen, with the checks a new screen must pass. |

### Testing

| Skill | What it does |
|---|---|
| [fungi-game-check](skills/fungi-game-check)  | Builds, tests, photographs and installs the game with one command each, and answers with a short pass or fail. |
| [fungi-playthrough](skills/fungi-playthrough)  | Plays each stage of the game like a player, with pictures and timings at every step. |
| [fungi-bug-hunt](skills/fungi-bug-hunt)  | Looks for bugs with tests, random play and rapid taps, then writes a plain list. It never fixes anything. |
| [fungi-bug-fix](skills/fungi-bug-fix)  | Fixes one bug. It writes a test that fails first, finds the cause, and makes the smallest change that works. |
| [phone-perf](skills/phone-perf)  | Measures speed, stutter, loading time and memory on a real iPhone, in the same report each time. |
| [phone-records](skills/phone-records)  | Reads the crash and memory records off an iPhone and lays out what happened as a timeline. |

## Licence

MIT. See [LICENSE](LICENSE).
