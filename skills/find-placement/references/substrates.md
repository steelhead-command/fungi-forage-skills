# Substrates, kinds and the species route (find-placement v0.1)

## Kind -> allowed spots.v1 surfaces (what check_placement.py enforces)
| Species kind (species file) | Allowed surfaces | Why |
|---|---|---|
| ground | ground, moss, trunk_foot, substrate_bed | grows from soil, litter or moss; root partners near a host's foot |
| bracket | log_side, stump_side, trunk_foot | C3: shelf on the side of wood, pores down; red belt "sometimes on living trees" (research/cascadia, row 1) |
| cluster | log_top, log_side, stump_top, stump_side, trunk_foot | dark honey fungus: "a clump on wood" (RESULT-W20); butt and root clumps at a trunk foot |

## Oregon species today (species.v1, board file sha256 a30f2c27...; quotes from the file)
| Species | Kind | Substrate (file words) | Old growth | New growth | Timber plantation | Alder creek | Burn | Kit |
|---|---|---|---|---|---|---|---|---|
| Northern red belt | bracket | "dead logs: dead conifer and hardwood wood" | log spots | log spots | log spots | log spots | log spots | W9 red belt (log spots; the app rolls it) |
| Pacific golden chanterelle | ground | "ground, with conifer hosts" | yes | yes | unclear (off) | no source | no source | chanterelle_1, chanterelle_2 |
| Dark honey fungus | cluster | "wood: a clump on wood" | yes | yes | yes | no source | unclear (off) | dark_honey_fungus (W20) |
| Blue knight | ground | "ground under conifers, esp. western hemlock" | yes | yes | yes | no source | no source | blue_knight (W20) |
| Burn morel | ground | "ground, in coniferous forest after slight to moderate burning" | no source | no source | no source | no source | yes | none yet (listed `no_kit`) |

So per forest kind, today: old growth and new growth 4 species (3 drawn + red belt on logs); timber plantation 3 (dark honey, blue knight + red belt); alder creek 1 (red belt on logs only); burn 2 (red belt on logs; burn morel needs a kit).

## Adding Oregon species (the route to "30 species")
1. Candidates with substrate, host and forest type already researched: `research/cascadia/species-candidates.md` (45 Cascadia species, sources numbered, opened 23 Oct 2026; shortlist of 12 at "Best for the game"). Examples by substrate: logs (West Coast reishi, conifer chicken of the woods, toothed jelly, orange jelly spot, turkey tail on hardwood: alder creek candidate), base of a living conifer (dyer's polypore, western cauliflower mushroom), cones (fir-cone mushroom on Douglas-fir cones, earpick fungus), soil under conifers (white chanterelle, matsutake, red-juice tooth, western painted suillus with Douglas-fir only), burn (veiled polypore on conifers killed in the past year "by fire, insects or other causes").
2. A candidate enters the game only as a species.v2 row on the board (mail plus version bump, contracts/species.v1.md) with, per forest kind, `grows` + source + quote. Forest type words in the candidate list ("Douglas-fir forest floor") are not stand ages: map them to our five kinds only where the source says so; otherwise `unclear`.
3. Then it needs a kit (fungi-mushroom-builder + break-line) before it can be drawn; until then it is listed `no_kit` and may still be rolled by the app on matching spots if the app has a model for it.

## Substrate words -> surface (for new rows)
| Source says | Surface | Host / side field |
|---|---|---|
| "ground", "soil", "duff", "humus", "litter", "needles" | ground | ground |
| "moss", "mossy" | moss | ground |
| "base of", "roots of", "butt" + a tree | trunk_foot | trunk:<id>, host species named |
| "stump", "stumps" | stump_top / stump_side | stump:<id> |
| "log", "logs", "dead wood", "fallen" | log_side / log_top | log:<id> |
| "buried wood", "woody debris" in soil | ground | `substrate: buried_wood` |
| "wood chips", "sawdust" | substrate_bed | bed:<id> |
| "cones" | ground | `substrate: cone` (+ cone species) |
| "dung" | none in forest kinds | not placed in Oregon stands |
