# From the map to the first forest that runs (steps 2 and 4 to 7)

These steps were done for Oregon between 6 Nov and 26 Dec 2026, by many cards. [DONE HERE for Oregon] unless a line says otherwise. The locked skills `blender-to-phone`, `forest-dressing` and `find-placement` hold the detail; this page gives the order, the commands and what they do not say. All commands from the working copy `W`.

    BL=/Applications/Blender.app/Contents/MacOS/Blender
    PY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13

## Get a working copy

    zsh B/tools/lane.zsh <folder> ls/<new branch> <start commit>     # a clone in G/night-run/wt, costs almost no disk
    zsh B/tools/macjob.zsh <command>                                 # every heavy job goes through this

Start from the newest release branch, not from a memory of its name: `H for-each-ref --sort=-committerdate --format='%(refname:short)' refs/heads | head`.

## Step 2: which mushrooms

1. The kinds stand in `W/V5Rules/Sources/V5Rules/Resources/v5-species.json`, a yes or no for each forest type, each with its source. The file is a contract: a test holds it byte for byte. The board's front desk changes it, not you.
2. A kind may stand in the forest only with a "yes" for that forest type (V41). Proof: `python3 W/tools/foray_kinds.py --check`. Its table `STANDS` needs a line for the new forest. [ONLY THOUGHT OUT for a new type]
3. A kind also needs a finished 3D model, or it cannot stand there. Models: `W/Art/finds3d/<kind>`. Making one is its own work (skill `fungi-mushroom-builder`, facts first with `fungi-species-profile`).
4. **Which trees stand near** decides more than the forest's name: most of these mushrooms live on roots of certain trees. Write the partner trees from the source on the facts card.

## Step 4: the place on the map

Oregon: `W/Art/maps/oregon/map.json` holds the stands (centre, 25 m core, 200 m square, ground heights, habitat). How a stand was picked: `W/Art/maps/oregon/STANDS.md`; sources and licences: `W/Art/maps/oregon/SOURCES.md`; tools: `W/Art/maps/oregon/tools/stands.py`, `stand_stats.py`.

- **Same region, other forest:** choose a stand of that habitat on this map and give it a free id.
- **Other region:** [ONLY THOUGHT OUT] a new `map.json` in the same form: ground heights (for the United States the USGS elevation model that Oregon used), kinds of vegetation (LANDFIRE there), three or more candidate places with coordinates and evidence. For Norway a map exists already: `W/Art/maps/nordmarka`. Its tools show the same way with Norwegian data.
- **The cheapest honest way for a trial:** [ONLY THOUGHT OUT] take real ground heights of 200 x 200 m and leave the big table map out. The forest runs without a card on the table map.

## Step 5: the kit and the first forest file

1. Write the habitat's preset in `W/Art/maps/oregon/stands/presets.json` from the facts card: trees a hectare, stem widths, heights, crown start, plants, logs, floor. How: `PRESETS.md` beside it. Every number has a source or the mark `[p]` for "picked by us".
2. The machine stops with "has no model kit yet" for a kind of tree or plant it does not know. That is right: build the kit first, never let another tree stand in for it. The kits sit in `W/Art/maps/oregon/stands/tools/` (`trees_v5.py` and its neighbours).
3. One golden tree first, judged close up and from 10 m. Then the forest.
4. The run: `zsh W/Art/maps/oregon/stands/tools/make_stand.zsh <id> [tex build bake export look usd seethrough sheet check]`. Quick try: `STAND_ARGS="--quick"`. It writes its own times to `exports/oregon_stands/<id>/bake/_logs/times.tsv`.

**Four things the machine's own text does not say:**
- **It writes into the old lab folder** (`W/EngineLab/Resources/Engine/oregon_<id>`). The game reads `W/FungiForage/Stands/oregon_<id>/`. Copy the finished files over.
- **Its lock file lies in another working copy** (`G/wt-v5-rules/...`). If that folder is gone, the first stage fails. Look before you start: `ls G/wt-v5-rules/.claude/skills/fungi-game-check/scripts/lock.zsh`.
- **Today's old growth does not come from this machine.** It comes from a later, better set of tools, `tools_gold`, that lies only on side branches (`where-tools-live.md`). **For a new forest take `tools_gold`.** Bringing it to the release branch is a job of its own. [ONLY THOUGHT OUT]
- **Both Oregon files are full** (1,488,000 triangles). In a new one keep room for what comes later: 24,000 for the loose floor. Logs, feet and stumps pay for themselves with faces nobody sees.

**What the finished file needs, or the later steps cannot work:**

| Needs | Why |
|---|---|
| pieces by name and kind: floor, needles, trunks for each kind of tree, crowns, logs, ferns, small plants | the game and all tools find them by name |
| a second set of picture places for the light | the light is a picture of its own |
| wood that will move apart from trunks | the wind moves boughs, never trunks |
| each trunk closed all round, also behind | the player turns all the way |
| no piece twice in one place | far crowns lay twice and flickered (V623) |
| pictures inside, not squeezed | "Art is never compressed" |

## Step 6: standing places, mushroom places, glides

1. Three standing places in the stand's `_scene.json` and `_spots.json`. Each needs a clear view of 6 to 8 m, no trunk within arm's reach and something different to see from the others. The locked skill `find-placement` has the rules.
2. All places where a mushroom may stand:

       $BL -b -t 2 --factory-startup -P Art/maps/oregon/stands/tools/foray_places.py -- <id>
       $BL -b --factory-startup -P Art/maps/oregon/stands/tools/foray_places_check.py -- <id>

   Out: `FungiForage/Resources/Foray/oregon_<id>_places.json`. The second program judges by its own reckoning. Old growth has 357 places, new growth 212.
   **The tool also draws a pin map of every place** (`build/w400-sheet`). Do not open it for Luke, do not copy it anywhere (V237).
   For a forest in another folder: `--stands <folder> --file <json>`.
3. Never in the open (V69): cover 0.1 to 0.5 m away, at least a quarter of the mushroom seen from its viewpoint, at most 8 m away.
4. Bent glides, so that no flight goes through a trunk:

       zsh tools/forest_safety/check.zsh --solve      # writes _glides.json. A forest with very many places took 25 minutes
       zsh tools/forest_safety/check.zsh --clear      # the glides as the game flies them
       zsh tools/forest_safety/check.zsh --taps
       zsh tools/forest_safety/check.zsh --self-test  # four planted faults, all must be caught

   Its list of forests stands inside the tool. A new one has to be added there. [ONLY THOUGHT OUT]

**Do this step again** whenever a trunk, a log or the ground changes place. Tree feet and logs were made so that they do not: they keep the seats of the mushrooms to within a few millimetres.

## Step 7: the name in the game

`oregon-in-the-code.md` has the list. Then the first start in the Simulator, no player's build. The forest must open without any of the later files (no logs, feet, floor, shelters): each of them is a file beside the forest, and a missing one means "as before". Old growth showed that for logs, feet and floor with the words `-realLogs today`, `-realFeet today`, `-realFloor today`. [DONE HERE for old growth]
**No shelter file, no wind:** a new forest stands still until step 15.
