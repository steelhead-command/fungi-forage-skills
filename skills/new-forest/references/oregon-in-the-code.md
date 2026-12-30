# Where the game knows only our two forests

Searched on `ls/ground-13`, Tue 29 Dec 2026. Search again on the day, code only:

    H grep -n '"D1S1"\|"D1S2"\|oregon_' ls/ground-13 -- '*.swift' '*.py' '*.zsh'

**Always give the file kinds.** The same search over the art took 21 GB of memory.

Nobody has done this change. [ONLY THOUGHT OUT]

## Numbers and lists that a new forest needs a line in

| File in `W/Kit/Sources/Engine` | What stands there for each forest |
|---|---|
| `FilmLook.swift` | which forests have the film look (`forests`), and for each of the three standing places how high above level a mushroom may show (`degrees`). It keeps the look's soft edge off them. A test compares it with the places file. Without a line: 12 degrees, the safe value |
| `GroundBlend.swift` | how strong the ground's sun may get, the finer litter close up. A forest file without a known name gets nothing |
| `ForestAir.swift`, `ForestAirTrees.swift` | what falls, its colour, the ground's light and strength of colour, and the table of landing spots (made by `W/tools/forest_air_trees.swift`) |
| `EdgeMend.swift` | which pieces get the ragged outline; three single repairs of old growth |
| `SmallLooks.swift`, `BarkDepth.swift` | which bark pictures are replaced |
| `FallenLog.swift`, `RealLogs.swift`, `RealFeet.swift`, `NewFeet.swift` | which forest wears which log and foot files |
| `FloorPieces.swift`, `OldFloor.swift` | which forest has loose pieces, and which old lumps leave |
| `VineMaple.swift` | plants that are left out while reading |
| `ForestWorld.swift`, `ForestParts.swift`, `SitsIn.swift`, `Spots.swift`, `WindReach.swift`, `WindShelter.swift`, `FullColourLight.swift` | the forest's name in file names |

App side, `W/FungiV5/Sources`: `ForageEdition.swift` (**the list of forests of a run is `trailForestsInGame`**), `ForayPlaces.swift`, `OregonMap.swift`, `TableMap.swift`, `StandPackDownloads.swift`, `ClearGlides.swift`, `FernFloor.swift`, `GoldenStand.swift`, `GameStore.swift`, `FungiV5App.swift`, `EarlyForest.swift`.

Rules, `W/V5Rules/Sources/V5Rules`: `ForayBook.swift` (the order of the forests), `LabGoals.swift`, `Species.swift`, `Tuning.swift`.

Tools: `W/tools/frame_cost`, `W/tools/forest_safety`, `W/tools/forest_air_mac.swift`, `W/tools/forest_air_trees.swift` (knows only the trunks of Douglas-fir and hemlock), `W/tools/forest_parts/split.py`, `W/tools/foray_kinds.py` (a table from code to forest type), `W/tools/make_wind_reach.swift`, `W/tools/wind_hiding_check.swift`, `W/tools/packs/build_packs.zsh`, `W/Art/maps/oregon/stands/tools/make_stand.zsh`.

## What a new forest's files are called

Everything hangs on one name, `oregon_<id>`. Many tools build the name themselves from `oregon_` and the id. **The cheap way for the first forest of another region [ONLY THOUGHT OUT]:** keep the word `oregon_` in the file names although it is wrong for that forest, give the forest a free id, and do the renaming once, later, as a job of its own. The other way is to teach every place above a second word first. The front desk picks; the default is the cheap way, because it breaks no test of the two forests that stand. No player ever sees these names.

A forest of the same region needs a free id on the same map, so neither way matters there.
