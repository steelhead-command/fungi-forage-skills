---
name: find-placement
description: "Place mushroom finds in a FungiV5 forest stand where they really form: species -> forest kind -> substrate (soil and litter, moss, base of a living host tree, roots, stump, fallen log, buried wood, wood chips, cones) -> where on that object (true size, orientation, clusters, max per log) -> spots in the stand (partial cover, never in the open, seen from a viewpoint) -> which species may roll on each spot -> check with a pin-map sheet per stand. Use for 'place the mushrooms', 'where do finds go', 'species per stand', 'pin map', 'spots', 'red belt on logs', 'never in the open', 'which species in a burn / alder creek', or before building any Oregon or Nordmarka stand. Not for modelling a mushroom (fungi-mushroom-builder), the tear (break-line), baking (blender-to-phone) or cover and trees (forest-dressing)."
---

# find-placement

Version 1.0, 7 Nov 2026 (W66 step 0, mini). 0.1 the recipe and `check_placement.py`; 1.0 merges a second step-0 run:
the sourced species x forest kind x substrate table for every app species (`references/species-substrate.json`, with
Cascadia candidates for species.v2) and `scripts/placement.py` (per-spot species pools shaped for the app's StandTable).
Folds together pieces that lived in five places: the stand generator's 30 spots
(`Art/maps/oregon/stands/tools/stand_gen.py` spot step, `stand_finds.py` finds step, `*_spots.json`, Kit `Spots.swift`),
the board's species file (species.v1, `handoff/v5/board/species/v5-species.json`, built from RESULT-W20 and V41/V43/V47/V70/V71),
the bracket rules (C3), contact and litter (break-line 7b), visibility and "never in the open" (forest-dressing 5, V20, V69).
Files: `references/substrates.md` (kind -> surface, substrate words -> surface, the species route),
`references/species-substrate.json` (the sourced table, quotes per cell), `scripts/check_placement.py` (stand check, pin map,
find stills), `scripts/placement.py` (`plan`: per-spot pools and StandTable block; `check`: the same rules plus candidate rows).

Luke, 7 Nov 21:20: "placing the mushrooms in the map ... based on locations that are realistic and mapped across where the
mushrooms can actually form (on the ground, at the base of trees, on logs, etc.) ... develop them so we can reuse that recipe."

## Rules (quoted from DECISIONS-V5)
- **V41**: "Keep both, and only place them where sources say". A species goes only in stands where its source says it grows; [p] cells stay off.
- **V43**: "We have it RNG on certain logs and certain stands, just like all the other mushrooms have unique placements throughout the maps." Red belt on dead logs in stands that have logs, its own chance per log spot and per stand.
- **V47**: blue knight "under conifers" (old growth, new growth, timber plantation); not alder creek or burn.
- **V70**: alder creek and burn get the red belt on log spots until a sourced species is found; that search goes into species.v2. (Since W49 the burn also has the burn morel, V71: "The burn stands will definitely have morels".)
- **V69**: finds are never placed in the open on purpose: "This should be a hunting game ... this is the core mechanic." Every find near cover or partly hidden, still findable.
- **V20**: "Mushrooms aren't really in ferns, but they can be close to ferns." Never inside a fern.
- **C3**: true size; brackets "8 to 22 cm", "at most three bracket fungi per log, and some logs only have one"; "each mushroom is going to have a different rule for how it exits out of its substrate"; pores face the ground, woody tissue joined straight onto the wood; on a fallen log new shelves form level with the ground.
- **V29**: 30 mushroom spots per stand. **V44**: every find is baked in its stand's light.
- **V87** (Luke, 7 Nov): "You have 30 species that you can litter throughout these areas". Honest count: the bundled species file has 34 ids, but only 5 are Oregon species (red belt, Pacific golden chanterelle, dark honey fungus, blue knight, burn morel); the other 29 are Nordmarka. More Oregon species need sourced rows first (species.v2, see references/substrates.md). Never place one by guess.

## Recipe
1. **Species -> forest kind.** Read the board species file, never a copy. For the stand's habitat: `yes` = place it; `if_logs` = wood log spots only; `unclear` / `no_source` = off. Record the file's sha256 in the stand json (the generator does). If a habitat ends up with no ground species, say so in the report (alder creek today: red belt only).
2. **Species -> substrate.** Each species gets one or more substrates from `references/substrates.md` (the species file's `substrate` words, quoted). The substrate decides the spots.v1 surface and host:
   | Substrate | surface | host | Notes |
   |---|---|---|---|
   | soil / needle litter | ground | ground | most root partners; host tree within reach (step 4) |
   | moss | moss | ground | moss on the floor near logs, flares, mound tops (golden r4/r5: never a moss carpet) |
   | base of a living tree | trunk_foot | trunk:<id> | name the host species; root partners and butt rots |
   | roots | ground or trunk_foot | trunk:<id> | within the host's root zone, 0.3-3 m from the trunk [p] |
   | stump | stump_top, stump_side | stump:<id> | cluster species seat on the sawn top (wood line z = 0) |
   | fallen log | log_side, log_top | log:<id> | brackets on the side, level shelves; clusters on top or side |
   | buried wood | ground | ground (+ `substrate: buried_wood`) | spots.v1 has no surface for it: side field |
   | wood chips | substrate_bed | bed:<id> | not in the Oregon forest kinds today |
   | cones | ground | ground (+ `substrate: cone`) | tiny finds; side field |
   A substrate spots.v1 cannot name goes in the stand's spots file as an extra `substrate` field (the stand files already carry extra fields: `setting`, `bracket`, `surface_err`); a spots.v2 by mail if the app must read it.
3. **Where on the object.** True size from the species file or profile (C3), never scaled up to read better (the old hunt scene's bigger-than-life sizes are a noted deviation, not the rule).
   - Bracket: side of a fallen log (decay class 1-3), shelf level with the ground, pores down (pore normal below -0.9), >= 10 cm open under it, 1-3 per log (C3), 8-22 cm wide.
   - Cluster on wood (dark honey fungus): seat by the kit's wood line, never its lowest vertex (W19); the base pad on the real wood surface, cords buried (break-line 7b); one clump per stump or log [p].
   - Ground: stem base sunk 5 mm, torn rim >= 2.5-3 mm over the ground, turned so the tear's low side faces downhill (stand_finds `place`); singles or a few together; litter and contact in the patch, not a decal (W12).
4. **Spots in the stand** (the generator's spot step, 30 per stand):
   - candidates by setting: `beside_fern` (0.1-0.5 m from a fern edge, never inside: stem outside the crown by a quarter of the cap radius, no card within the cap radius), `by_log` (log side, log top, stump top, within 0.5 m of wood), `trunk_foot` (at a living tree's foot);
   - **no `open` setting** (V69): a ground spot further than 1.0 m from a fern and 0.6 m from a log is dropped unless it is a trunk foot. (D1S1-D1S3 still carry 7 `open` spots each: rebuild them with this rule, or the app must give those spots chance 0.)
   - root partners only within reach of a host tree of their host list (chanterelle and blue knight: a conifer; name the trunk id in `host` when it is a trunk foot);
   - every spot `seen` from >= 1 viewpoint, `clearance` >= 0.05 m, `surface_err` < 0.02 m (spots.v1);
   - keep spray cards 2.5 m from viewpoints and 1.5 m from glides (golden r1), and keep roots and plants off the find's sight lines (`flush_roots`).
5. **Visibility.** First-hit rays to 60 cap-top points from every viewpoint (plant cards solid). Findable = from one viewpoint >= 25 % clear and the cap >= 14 px wide at 1200 px / 70 deg [p]; written as the find's `visibility_check`, and `visibility` is `near_cover` (V69 replaced the old "1 in 3 open" of V20/scene.v2). A 10 cm cap is >= 25 px only within ~3.5 m: sort candidates by distance (W18). The find glide must not cross a solid before 85 % of the way (golden r1).
6. **Chance per spot and season.** The stand says where a species MAY grow; the app rolls which one shows and when (V43: its own chance per log spot and per stand). Write per spot `may_grow` (species ids that pass steps 1-4 for that spot's substrate) in the check's placement file; seasons come from the species file when it carries them (species.v1 has none: a gap, the app's season rules stand). Kits: each placed species with a shipped kit appears once as a baked find (stand_finds `SPECIES_KITS`); species without a kit are listed `no_kit`, never drawn with another species' model.
7. **Check** (every stand, before export is called done):
   `python3 .claude/skills/find-placement/scripts/check_placement.py <stand>_scene.json [--species <file>] [--stills <dir>] [--out <dir>]`
   - FAIL: a find whose species is not `yes` (or `if_logs` on wood) for the habitat; a find on the wrong substrate for its kind; a find or spot in the open; a find not findable; > 3 bracket spots on one log; a spot seen from no viewpoint or with clearance < 0.05; a species-file sha256 different from the one the stand was built with.
   - Writes `<stand>_pinmap.png` (top-down, every spot coloured by substrate, bracket spots ringed, finds labelled by species, viewpoints with their look direction; below it up to 4 find close-up stills) and `<stand>_placement.json` (per spot `may_grow`, per species where it may appear). Look at the pin map; put it on the stand's contact sheet.
   - Table-aware second opinion and a map-wide grid: `python3 .claude/skills/find-placement/scripts/placement.py check <scene.json> [...] --sheet-dir <dir>` writes `pins_<stand>.jpg` per stand and `pins_overview.jpg` (hollow = open spot, cyan ring = bracket spot, white ring = find, red X = break) and also knows the species.v2 candidate rows (warns "not in the species file yet").

## How a stand builder calls it
1. After the spot step, before choosing finds: `python3 .claude/skills/find-placement/scripts/placement.py plan <stand>_spots.json --habitat <kind> --stand <id> --elev <map.json height_m.origin> --out <stand>_placement.json`. Each spot gets `substrate`, `pool` (species that may grow there; open spots get `[]`, V69) and `chance_per_48h` (Tuning.defaultChance 0.5 [p]); `stand_table` is shaped for V5Rules `StandTable` (`spotIDs`, `spotPools`, `spotChances`), so the phone rolls only sourced species on each spot (the app draws equally from a spot's pool). Species are labelled `[species.v2 candidate]` when the app's file lacks them, and `[p host-match]` only with `--host-match`.
2. Draw one baked find per placeable species that has a kit, on a spot whose pool holds it (never another species' model).
3. After the build: `check_placement.py` (FAILs block export) and the pin map on the stand's contact sheet; list the stand's species from the plan's `species_placeable`.

## Species x forest kind x substrate (table v1.0, quotes per cell in `references/species-substrate.json`)
Built only from the board species file (species.v1), `Context-Library/cascadia/species-candidates.md` (rows), `ecozones.md` and `host-trees.md` (Pilz 2003, Smith 2002, Larson 2016), W20-CHOICE.md and C3. Levels: `yes`, `if_logs`, `host_match` (the source names only host trees that are the main trees of that kind, the V47 basis; OFF by default because V41 keeps [p] cells off; `--host-match` turns it on for a rough draft pending a V47-style ruling), `unclear`, `no_source`, `not_surface` (underground, no stem to break, V19).
| Kind | In the species file now | Sourced candidates for species.v2 | host_match only (off by default) |
|---|---|---|---|
| Old growth | Pacific golden chanterelle, dark honey fungus, blue knight, red belt (log spots) | white chanterelle ("Fruits in young and old stands", Pilz p. 50), blue chanterelle ("found only in old forests", Pilz p. 52) | red-juice tooth (duff under conifers), fir-cone mushroom (Douglas-fir cones), questionable stropharia (woody debris, conifer forest) |
| New growth | chanterelle, dark honey fungus, blue knight, red belt (logs) | white chanterelle (25- and 55-year stands) | red-juice tooth, fir-cone, stropharia |
| Timber plantation | dark honey fungus, blue knight, red belt (logs) | none | red-juice tooth, fir-cone, stropharia |
| Alder creek | red belt (logs) | none | stropharia ("(sometimes hardwood)") |
| Burn | burn morel, red belt (logs) | none | none |
Not placeable in any kind: snowbank fairy helmet (unclear: rotting wood "particularly those with Abies", above 1,000 m, no Abies in any preset), noble polypore (noble fir only; in no stand), wine-colored pogie (underground in every age class), dung-loving bird's nest (dung, chips), and 18 European or cultivated app species with no Oregon source (bay bolete, porcini, oyster, shiitake, ...).
Substrate per species: red belt fallen log side (C3); dark honey fungus tree base, stump, log (clumps); chanterelles, blue knight, red-juice tooth, blue chanterelle soil/litter and floor moss; burn morel burned soil (duff 92 % consumed, so not moss), "clumped under 7 m"; fir-cone a Douglas-fir cone; stropharia buried wood or chips. Seasons are in the table (e.g. burn morel first spring only; chanterelle Sept-Nov) but not applied: the game has no season clock.

## Gaps (say them in every report)
- Alder creek and burn are thin: no sourced alder-wood or burn species besides the red belt and the burn morel (V70 search open; ecozones.md: "no survey of the fungi that rot down red alder logs was found"). Candidates to source next: turkey tail (hardwood dead wood) for alder creek, veiled polypore (conifers killed by fire) for burns (species-candidates rows 17, 10; not in the app).
- Burn stands D2S2 (772 m), D3S3 (877 m), D7S2 (671 m) lie below the burn morel source's 1,000-2,000 m; the game has no elevation rule.
- spots.v1 has no roots, buried-wood or cone surface, and spots do not name the nearest tree's species, so "especially western hemlock" or "Douglas-fir only" cannot be checked yet.
- Clusters vs single unsourced for both chanterelles and the stropharia; red-juice tooth has no Pacific Northwest size; burn morel has no size here and no kit.

## Lessons (newest last)
- 2026-11-07 (W66 step 0): before this skill, the pieces sat in five files and no pin-map sheet existed for any stand; the "pin maps" were the spots json files and the table map's pins. D1S2 (scene.v3) has 30 spots: moss 11, ground 8, log_side 4, log_top 3, trunk_foot 3, stump_top 1; settings beside_fern 14, by_log 9, open 7. The 7 open spots predate V69.
- 2026-11-07 (W66 step 0): Luke's "30 species" are the 34 bundled ids, 29 of them Nordmarka. Oregon has 5 sourced species; alder creek has only the red belt on log spots. Say this in every stand report rather than filling stands with unsourced species.
- 2026-11-07 (W66 step 0, first check run on the D1S1-D1S3 copies in EngineLab, `--legacy`): all three FAIL on V69. Blue knight is `visibility: open` in all three; chanterelle_2 is not findable in D1S1 and D1S2 (no view with >= 25 % clear and >= 14 px); 3-4 non-trunk-foot `open` spots each; D1S2/D1S3 were built with the older 4-species file (sha 855000ab..), D1S1 records no sha. Rebuild the D1 stands with this recipe before calling them done.
- 2026-11-07 (W66 step 0, merge): two step-0 runs wrote this skill at the same time on ls/v5-demo; the second hit a rebase conflict and merged by hand (no force). Before writing a skill a card names, `git fetch` and look for it on the target branch first.
- 2026-11-07 (W66 step 0): the app's 31 model ids and the species file's 34 ids are different sets; the Cascadia shelf (species-candidates.md) is what lets Oregon grow past 5 species. Sourced by stand age: white chanterelle and blue chanterelle only; the rest are host-only (V47-type) and stay off until Luke rules.
- 2026-11-07: under V69 the 7 open spots per D1 stand grow nothing, so a D1 stand has 23 mushroom spots, not 30; raise the cover shares in presets if 30 growing spots are wanted.

- 8 Nov 2026 (W66, 27 Oregon stands in one night): lessons in .claude/skills/forest-dressing/references/LESSONS-W66.md. Short version: build a kit before its first stand; check "never in the open" during the build, not after; card foliage seen from behind fails see-through; the app passes 4 GB at 27 bundled stands, so load on demand.
- 2026-11-28 (W109g): every one of the 20 new floor sets kept exactly the finds the game had (same names and count, 2 to 9 per stand) and every find picked with Pick v3 from its close view; no find spot moved in the game's files. The sets' own moved red belts (D5S2 12.6 and 15.9 m, D3S2 9.77 m) stay as the sets have them, for Luke's eye. Rule: compare find names game-today against the set before copying, and test picks per stand with the switch on.
- 2026-11-29 (W109h): measure moved finds against the scene json the GAME bundles, not against the art card's own earlier build. RESULT-W109e listed D5S3's biggest move as blue knight 02 by 1.21 m, but the game carried W109c's D5S3. Against the game, five D5S3 finds moved 0.8 m or more (dark honey fungus 02 by 1.48 m, blue knight 02 by 1.26 m, red belt 01 by 1.00 m, dark honey fungus 03 by 0.97 m, dark honey fungus 01 by 0.81 m). Rule: diff `x, y, z` per find file name, bundled json against new json, and give each find that moved 0.5 m or more a before-and-after still.
- 2026-11-29 (W109h): the finds-kept step kept every name and count on all four W109e plantation sets (8, 8, 8, 2), and every find picked with Pick v3 with the switch on. Moves of 0.5 m or more stayed on the same spot id (spot ids do not move), so a test on spot ids alone would not catch a move.
- 2026-12-08 (W182): the spots file's unused places look different from the finds' own: every baked find sits in a patch of fine litter cards, the spots on the bare, coarser floor texture (pale thick needles close up), so a moved mushroom is told by the FLOOR as much as by its missing shade. Look at the floor close up before choosing places, not only light and cover.
- 2026-12-08 (W182 rung 1): a moved mushroom's pale rim did not come from a wrong floor height (the spots file is within 0.04 mm) but from the home litter cards that hid it. Fix: 6 to 9 mm deeper per kind, soft shade, litter in the floor's own colours (ForestSeat.swift). A spot marked `moss` may be drawn as needles: ask the drawn floor, not the file.
- 2026-12-08 (W400): "within 0.5 m of a fern or log" let places into the open: the near log was buried, or the near fern was one frond's tip. The rule passed every check; the pin map showed it. Fix: the cover must rise 0.1 m over the floor, and a fern must have 0.05 sq m of leaf within 0.6 m. Rule: measure cover that hides, and look at the pin map before believing a green check.
- 2026-12-08 (W400): a forest file's logs have four-sided faces that are not flat; cut into triangles another way, their tops lie mm and degrees off, and 27 places failed. Use the faces as Blender's own search tree cuts them. The log shape also holds broken stumps as wide as long: take log tops only from long pieces.
- 2026-12-08 (W400): places for a shipped forest come from its floor file alone (`Art/maps/oregon/stands/tools/foray_places.py`, about 10 s a forest, no bake; spots (x, y, z) is (x, y, -z) there). Taking the places with the fewest near neighbours first keeps 8 to 16 % more than a random order: new growth went from 191 to 214.
- 2026-12-08 (W402): the burn's places pass "within reach of a fern" but, from eye height, morels 2.7 to 4.6 m off stand on bare needles on the player's side (three of four looked at). Distance to cover does not say which side the cover is on. Rule: look from the viewpoint, zoomed on the mushroom, before calling a place hidden (V69).
- 2026-12-08 (W402): to see whether one area fills a run, deal 200 seeds in a throwaway V5Rules test (3 s, no Simulator) and count. Old growth: in one run up to 10 of the first 20 places fall in one 3 m circle (a quarter on average), and the log pile south of View 2 takes 30 % on average, 50 % at worst. The dealer spreads names, not ground. Rule: count by area, not only by name, before calling a long list "spread".
- 2026-12-08 (W401): the drawn floor leaves logs and stumps out, so a mushroom seated by it at a log place lands under the log. Fix: a kind of wood stands at the place's own height (`woodGuests`), with no shade or litter. Dark honey fungus's own black strands then hang in the air at a log's end: look at wood places close up, ends first.
- 2026-12-10 (W519): the places tool and its judge read only `FungiForage/Stands` and took every argument as a forest's name, and the pin map step died at its top-level numpy import on a plain Python. Fix: `--stands <folder>` and `--file <json>` [p] on both steps (the judge takes `--stands`, then any forest), the floor and pin pictures go beside `--file`, and numpy loads only inside Blender. First run on a fern_try forest: D2S2 127 places (ground 30, moss 43, log top 54), judge green. Rule: run `zsh Art/maps/oregon/stands/tools/test_places_any.zsh` (about 75 s, writes only build/w519) after any change to either file; with no new argument the three shipped places files must stay byte for byte.
