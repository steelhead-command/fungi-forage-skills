# How shadows reach the screen (Fungi Forage's baked forests)

From `B/plans/PLAN-shadow-skill-1219.md` parts 1 and 2, with what W1062 read and measured on 19 Dec added. File and line numbers are in NW = `night-run/wt/newgrowth-wood` (branch `ls/newgrowth-wood`, ba7dda014). "W1062" marks what this skill's own tool measured.

## In one line
Blender paints light (a sun with shadow, a fill light without shadow, sky, a canopy shadow sheet) into each forest's light pictures. The game draws **colour x light^2.2 x gain**, unlit, plus fog. Nothing is lit or shaded while the game runs, with one small exception under a mushroom.

## The game
- One shader graph draws the forest: `Kit/Resources/Materials/Baked.usda` line 8 ("lit = colour x lightmap^2.2 x Gain, unlit, colour alpha as a 0.5 cutout"). Inputs, lines 16-25: Colour, Lightmap, Gain, Cutout, FogDensity, FogStart, FogColour, Rim, RimPower, RimColour. No shadow input, no vertex-colour input. Locked file.
- The swap to that graph: `Kit/Sources/Engine/ForestWorld.swift`, `BakedSwap` (339), `baked(_:)` (353; Lightmap from the occlusion slot at 355).
- Gain = lightmap_max x 2^exposure_stops (`Spots.swift` 63). A shade that only multiplies the light picture by 1 or less needs no change to it.
- No light, shadow or ambient occlusion at run time (V44: "No live lighting, no other render path").
- The one exception: `ForestSeat.swift`, `shade(_:radius:)` (184-208). Under a seated mushroom it lays a see-through black disc, 10 to 16 cm across, lifted 1.2 mm.

## Everything that reads the floor's light pictures
1. RealityKit's own file import (the occlusion slot), then `BakedSwap.baked`.
2. `FullColourLight.swift` (`apply` 30, `read` 43, `swap` 65): re-reads the light pictures of `ground_` prims in full colour, straight from the same forest file. On for every Oregon stand when the "Floor colour" switch is on.
3. `ForestSeat.litter`: each needle uses the floor's material and the floor's light where it lies. A shade in the file darkens the needles with the floor.
4. In the join, not the game: `FungiForage/Stands.sha256`, `foray_places_check.py` line 67, `foray_places.py`, `ForestReadTests.swift`.
- Both loading paths read the one picture inside the forest file. A shaded picture needs no code.

## Which picture holds the contact darkening and the moss (W1062: read, then checked in the file)

| Floor | Colour picture | Light picture | Where the moss, the floor's colour and the maker's contact darkening are |
|---|---|---|---|
| Inner floor, the 45 m square (`ground_core_moss`, `ground_core_litter`) | A repeating detail tile: `tile_moss.jpg`, `tile_litter.jpg` | `ground_core_lm` (4096, about 1.1 cm a dot) | **In the light picture** |
| Middle floor (`ground_mid`) | `ground_mid_col.jpg` | `ground_mid_lm` (5.4 cm a dot) | **In the colour picture** |
| Far floor (`ground_far`) | `ground_far_col.jpg` | `ground_far_lm` (20 cm a dot) | **In the colour picture** |

- How the inner floor gets that way, `Art/maps/oregon/stands/tools/stand_gen.py`:
  - The floor's low colour (moss, needles, leaves, a large-scale value noise) is multiplied by a contact node, reach 0.6 m, 8 samples, factor 0.45 + 0.55 x openness (lines 3082-3084), and by an under-plant factor (3085).
  - For the inner floor that colour is baked into a picture laid out like the light picture (3277-3284), multiplied by a plant shade, 0.4 + 0.6 x openness at 0.3 m (3318), and then **multiplied into the light picture** and divided by the tile's mean, 0.25 (3361; `TILE_MEAN`, line 68).
  - The inner floor's colour picture is set to the repeating tile (3092-3093).
  - Plant cards are hidden in that bake (3273). Logs get their own contact darkening, 0.3 m (3143-3144). Light pictures are direct + indirect light (3356).
- Checked in the shipped new-growth file: `ground_core_moss` draws `tile_moss.jpg`, `ground_core_litter` draws `tile_litter.jpg`, both wrapped "repeat" through `st`; both take light from `ground_core_lm.jpg`, wrapped "clamp" through `st1`.
- Measured: the moss tile's mean is 0.248, the litter tile's 0.228 (linear). So the moss tile draws 9 % brighter. The litter tile is mostly dark with bright needles (median 0.087), so averages, not medians, must be used on the drawn value.
- The rule that fits every floor: **measure what is drawn, colour x light^2.2, at the light picture's dots.** That is the contact number. The light picture alone is the shade number.
- For technique A nothing changes: a factor multiplied into the light picture darkens the drawn floor by the same factor on every floor.

## The forest files

| Forest | Floor light pictures | Triangles | Picture memory | Light gain base |
|---|---|---|---|---|
| New growth D1S2 | `ground_core_lm.jpg` 4096, `ground_mid_lm.jpg`, `ground_far_lm.jpg` (JPEG, colour stored at half size, so 16-dot blocks) | 1,488,000 (0 spare) | 577.1 MB | 28.092 |
| Old growth D1S1 | the same names as PNG | 1,487,666 | 553.0 MB | 11.277 |
| Third forest D5S2 | JPEG, same names | 926,156 | 523.8 MB | 11.6444 |

- Each floor mesh carries two sets of picture coordinates: `st` (colour) and `st1` (light). There are no vertex colours.
- The `logs` mesh is many separate pieces (W1062, joined by shared corners): new growth 2,176 pieces, 178 of them 40 cm or longer; old growth 3,494 and 614; third forest 1,540 and 471. A shadow job must list pieces first, or it shades every chip.
- Old growth's `logs` mesh holds no stump with lids (W1062 found none). If old growth has stumps they are in another mesh; check before its roll-out.
- New growth and the third forest have no usable Blender source. They can only be shaded from the shipped forest file.

## The bake's lights (why the bake alone leaves no contact shadow)
- Sun 12 degrees up, with shadow. Fill light, **no shadow**. Sky 0.34. Canopy shadow sheet at 35 m. Tree cards cast no sun shadow. (`stand_gen.py` 59-65, 3164, 3172.)
- Moss is pushed toward logs: `+ 0.45 * dl`, falling off over 1.2 m from a log (1698, 1700, 2907). So the maker puts the **brightest** ground exactly where the shadow belongs.
- Old growth: softer sun, more sky (0.62), a weaker floor contact node (0.70 + 0.30 x openness), moss weighted toward logs, trunks and stumps. Its dark band `GOLD_CONTACT` goes on the bark, not the ground.

## Why the new-growth leaning log looks afloat (W1062 numbers)
The object: `logs` piece 250, 5.0 m long, 5.4 m from place 2, bearing 182 (turn 3). On Luke's W1059 sheet it is "Place 2, turn 3: the leaning log".
1. **A bright stripe where the shadow should be.** Contact number 1.29: the drawn floor 2 to 20 cm beside it is 29 % brighter than the floor 50 to 100 cm out. By distance from the wood: 1.19 in the first 5 cm, 1.32 at 5 to 10 cm, 1.30 at 10 to 20 cm, 1.23 at 20 to 30 cm, 1.09 at 30 to 50 cm.
2. **It is the moss.** The strip beside the log is 85 % moss tile; half a metre out it is 6 %. The light picture alone reads 1.21; the brighter moss tile adds the rest.
3. **No dark crease at all.** Crease number 1.21. In Luke's video the same line reads about 0.55.
4. **The lights.** The fill light casts no shadow; the low sun's shadow is long and mostly swallowed by the canopy sheet.
5. **It is NOT in the air.** The plan said one end lifts up to 25 cm clear. Measured slice by slice, its underside is 3 to 17 cm **under** the floor along its whole length. The "25 cm" was a thin sliver at the tip: the top rim of the end face. It lies on a slope (the floor falls 35 cm along it) and is barely sunk at the low end (3 cm), so its sides curve away from the ground like a pipe on a table. That is exactly where a crease belongs.
- The plan's rough "1.04" for this log was its method (a straight line down a log that tapers and bends). Redone that way it reads 1.04 again; from the true outline it is 1.21 (light only).
- The stump on the same sheet (pieces 289-291, place 1, bearing 197): contact 0.94, crease 1.00, shade 0.98, sunk 32 cm. No glow, but no darkening either.

## All three forests today (W1062, objects within 9 m of a camera place)

| Forest | Objects | Contact median (range) | Crease median | Shade median | Logs 2.5 m or longer: count, contact median | Read as grounded (0.85 or less) |
|---|---|---|---|---|---|---|
| New growth | 16 | 1.24 (0.94 to 1.71) | 1.17 | 1.17 | 10, 1.33 | 0 |
| Old growth | 97 | 1.13 (0.56 to 2.01) | 1.10 | 1.14 | 36, 1.23 | 15 (none 2.5 m or longer) |
| Third forest | 269 | 0.96 (0.21 to 2.11) | 0.88 | 0.95 | 5, 0.94 | 98 |

Full tables: `B/sheets/W1062/W1062-contact-table.md`.
