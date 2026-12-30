# The menu of techniques (from PLAN-shadow-skill-1219.md part 3)

Hard limits every technique must keep: old growth 1,488,000 triangles and 553.5 MB picture memory; new growth has 0 spare triangles; about 57 frames a second on the phone; art never compressed; `Baked.usda` locked; no live lighting (V44); no downloads.

| | Technique | Triangles | Memory | Code | Needs Blender source | Main risk | Verdict |
|---|---|---|---|---|---|---|---|
| A | **Shade painted into the floor's light picture, made from the shipped forest file** | 0 | 0 | none | no | painted shade can read as a dirt stain (forest-dressing SKILL.md line 213) | **The default, all three forests** |
| B | Stronger contact in a full re-bake (raise the contact node, add a contact factor) | 0 | 0 | none | yes: old growth only | a whole round each try; touches everything | Old growth only, later, only if A reads as a stain |
| C | Lower the log slice by slice into the floor (forest-dressing SKILL.md line 101) | 0 | 0 | none | no (edits shapes) | shapes change: places, see-through and fingerprints must all be rerun | Held: V257 says logs stay as they are unless Luke says. For a raised end, on his word |
| D | Litter and moss piled against bases (V257 C) | adds | small | none | yes | new growth has 0 spare triangles | Held: Luke-only (V257) |
| E | See-through dark cards on the floor | adds | small | some | no | new growth has 0 spare; the forest shader only cuts out, it does not blend; a card has no fog | Only for things that move. Mushrooms already have one (`ForestSeat.shade`). Not for logs |
| F | Darkening by vertex colour | 0 | 0 | a new shader input | no | `Baked.usda` is locked; the files hold no vertex colours | Ruled out |
| G | Shadows made while the game runs | 0 | unknown | yes | no | breaks V44; the floor is unlit, so a light's shadow has nothing to land on (GUESS, not tested; not needed) | Ruled out by V44 |

## Why A
- Precedents in the repo: blender-to-phone SKILL.md line 95 (W210c: light-picture dots edited through `st1`, the file repacked, no re-bake) and `references/alder-creek-bake.md` line 87 (a contact factor multiplied into the light map "gives a crisp contact ring that the 64 spp lighting bake alone does not"). W1059 proved the repack on new growth's file.
- New growth and the third forest have no usable Blender source, so they can only be shaded from the shipped forest file.
- It costs the phone nothing: no shapes, no memory, no code, same frame rate.

## How A avoids the "dirt stain" trap
The shade is not painted by hand or by noise. It is worked out from the shapes: for each floor dot, how much of the open sky above it the wood blocks. That is what a real contact shadow is. The look target (`look-target.md`) says what it must look like: a thin dark crease at the meeting line, fading out within a hand's width or two, never a wide grey halo.

## What A cannot do (so it is not asked to)
- It cannot sink a log. A raised end stays raised (the gap number flags it; lowering is technique C, Luke's word).
- It cannot bank litter or run moss up the wood (technique D, and the wood's own pictures).
- It cannot take away the bright moss stripe the forest maker lays along every log. It can only darken through it. An object whose contact number stays over the pass mark after shading is listed as "moss glow".

## Shadows made while the game runs (why not)
- A light's shadow or RealityKit's grounding shadow: ruled out by V44. GUESS that it could not darken the unlit floor anyway; not tested, not needed.
- A see-through dark card, as `ForestSeat.shade` (lines 184-208): a disc 10 to 16 cm across. It works on any floor; 360 triangles and one draw a mushroom. Three faults for big objects: it carries no fog (the fog lives only in the Baked graph), it floats 1.2 mm so fine floor can poke through (GUESS), and it costs triangles new growth does not have.
- A second, darker light picture swapped in by code: possible without touching `Baked.usda` (`Lightmap` is a settable input), but it doubles the memory of each picture touched (a 4096 full-colour picture is about 85 MB). Baking the shade into the one picture costs nothing.
