# Into the game: files, code, words, order

[DONE HERE for old growth: `B/RESULT-W1269.md`, versions 11 and 12]. For another forest the code is there; what it needs is its own files and its name in `FloorPieces.swift` and `OldFloor.swift`. [ONLY THOUGHT OUT]

## 1. Files, all in `W/FungiForage/Resources/FloorPieces/`

| File | Holds | One for each |
|---|---|---|
| `<set>_atlas.png` | the picture | set |
| `<set>_shapes.bin`, `.json` | corners, triangles, list of shapes and pieces, `paint_level` (137 for `pnw`) | set |
| `oregon_<id>_floor.bin`, `.json` | one row of 48 bytes a piece; limit, counts, tones, standing places, seed, size of the forest file, checksum of the card, `made_from` for the logs | forest |
| `oregon_<id>_fitted.bin`, `.json` | shade and long sticks | forest |
| `oregon_<id>_light.png` | the light of the needles from above | forest |
| `oregon_<id>_log*`, `_oldlogs*`, `_feet*` | from `forest-wood` | forest |
| `SOURCES.md` | every source, licence, checksum, Luke's yes | the app |

**A changed forest file or a changed log file means: lay again, and renew the stamp `made_from`.** The game compares only the forest file's size; a test compares the checksum.

## 2. How the game draws them

- `W/Kit/Resources/Materials/FloorPiece.usda`: picture x light of the needles, brightness only, then the mist. `Baked.usda` is locked.
- `W/Kit/Sources/Engine/FloorPieces.swift`: one entity for each shape, copies through `MeshInstancesComponent`. `FloorChoice.swift`: which piece gets which shape.
- Three shapes a piece: near to 1.2 m, middle to 3.5, far to 6, by zoom and by size.
- **The limit** in the forest's file: over it the farthest go first.
- Copies are written anew after a turn of 4 degrees or a move of 5 cm.
- **The root of the floor and the ground are always drawn** (iOS 27 leaves out things whose box it thinks hidden). Test it over the box of a shade sheet, not over the copies.
- No touch shapes on any piece: the pull's drag would catch on them.

## 3. The order while a forest opens

1. New files, shapes, looks and light are read first.
2. **Only then the old strips and lumps go** (`FloorPieces.patches`). If one new file is missing, today's floor stays whole.
3. Every new look and shape is drawn once, 16 x 16 dots, unseen behind the loading page. The page waits at most 0.5 s for it.

**That unseen first drawing cured the stutter.** Without it each new look was built in the moment the player first turned. [DONE HERE: `B/RESULT-W1269.md`, 28 Dec 10:50] **Reading the files beside the forest file** instead of after it brought the loading from +1.4 s to about +0.4 s.

## 4. Words for tests

| Word | Does |
|---|---|
| `-realFloor today` | today's floor without pieces |
| `-realFloor film` | the thinner floor of the film |
| `-realFloor.places 1` | only standing place 1 |
| `-realGround today` | logs, feet and floor all back |
| `-realLogs today`, `-realFeet today` | the one part back |
| `-noUnseen` | without the unseen first drawing |
| `-watchHolds` | writes down the longest holds |
| `-filmWalk` | the film's walk by itself |

**A new forest's part must be on without a word** and have its own way back. Every launch by a helper: `-silent -soundOff`. No row in the Menu (V561).

## 5. Which phones

iPhone 16 and newer have the pieces, by the name of the graphics chip; an unknown name counts as new. **No iPhone of any kind has been measured with them.** [OPEN]

## 6. After Luke's yes

A yes for one place or one forest is no yes for the next one. The files' yes is asked again when the use grows (V619, V629: `facts_check.py` prints which rows speak of the first patch only).
