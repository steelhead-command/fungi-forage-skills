# The gaps against Luke's footage: which are light problems (forest-light)

**Added Sun 20 Dec 2026: V409 (Luke, 16:28) replaces the bar in the two paragraphs below.** "The texture files can be used both for Norway and Oregon because the ecotype is the same." His texture photos may now serve both forests, each with his yes for that file and that forest. This page is about light and still takes numbers only. The two paragraphs are kept as they were written.

**First, V360 (Luke, Sat 19 Dec 23:09):** "No, we're really just building a texture library with this and just really developing our plugs so we can plug in textures, plug in 3D renders once we build the Norwegian forest. We can borrow some of the forest design from this forest to Oregon because they're very similar in nature."

**So: Luke's Norway footage is a design reference for the Oregon forests. It gives measured targets (how bright, how coloured, how dark the crease). It is never a texture source there.** It builds a texture library for a future Norwegian forest. Every "his" number below is a target to measure against, never a picture to cut from.

Written by W1124, Sat 19 Dec 2026, from `B/plans/PLAN-light-skill-1219.md` part 2e. His words that rule this page: V332 "Texture and shading context"; V325 "The tree trunks still don't have roots connecting them to the floor of the first". His footage judges colour and look only (V332, V268). The cited lines were read again by W1124; none had moved.

Tonight's facts: `B/RESULT-W1086.md` (round c in the real game matches its game-light still) and `B/RESULT-W1087.md` (his fog and brightness numbers were measured again from the full-quality originals: "The numbers from this afternoon hold. Colours moved by less than one lightness point. The fog fade did not move at all.", its line 11).

## In plain words

- Some gaps between the game and his footage are **light** problems. They are fixed in a light picture, and the skill says which one and how it is read.
- Some gaps are **not** light problems. Changing light will not fix them. They are listed so nobody tries.
- Before judging a piece's colour, say which light it gets: colour or grey.

## Light problems (measured; the source is named)

| # | Gap | Numbers | Where the fix lives |
|---|---|---|---|
| L1 | Trunk feet too bright in old growth | Trunk 1.8 times the floor (0.121 against 0.066); his trunk is 0.24 to 0.45 times his floor (`B/reviews/W1084-critic-build.md` line 74) | Grey bark light: W1067 (recipe R2) |
| L2 | New growth's floor is orange | Colour strength 0.40 on screen; his litter 0.16 to 0.26; old growth 0.24, a match (same file, line 77). The light pictures agree: 0.37 against old growth's 0.21 (`light_levels.py`) | The inner floor's colour lives in its light: W1073 (recipe R3) |
| L3 | Old growth's floor moss is half as colourful as his, and glows against the litter | 0.20 against 0.36 to 0.37; moss against litter 1.74, his 0.88 and 0.42 (`B/RESULT-W1083.md` lines 146 and 148) | Floor light. No card yet |
| L4 | New growth's log moss is twice as colourful | 0.55 against 0.27 to 0.29 (line 149) | Log light, colour-read there: W1073 |
| L5 | The crease where wood meets ground | Was 1.16 at the leaning log, his about 0.55; now 0.59 (ground-shadows `SKILL.md` part 10; W1066 joined) | Done for that log; ground-shadows for the rest (recipe R1) |
| L6 | Moss against the bark beside it | His about 2 times; best in the game 1.13 (`B/RESULT-W1086.md` lines 23 and 35) | Light can lift or darken; open |
| L7 | Stills that lied | Old tool 4.3 to 5.6 levels off; 48,654 green dots against the game's 31,203 (`B/RESULT-W1082.md` line 334; `B/RESULT-W1085.md`) | W1092, then this skill's truth check (recipe R4) |
| L8 | Few brightness steps on the near floor; JPEG light in two forests | 13.3, 9.7 and 24.1 levels (`light_levels.py`; 14, 11 and 25 counting both ends) | A known limit. No card: those two forests have no usable Blender source, and art is never saved again |
| L9 | Bark warmer in the game than in stills | 107, 96, 88 against 97, 96, 95 (`B/reviews/W1084-critic-build.md` line 21): the bluish bark light is read grey | Held option only (recipe R6) |

## Not light problems

- **N1. Fog colour and where it starts.** Settings, W1098.
- **N2. His bark is dark and wet.** That is mostly the bark's colour picture. Light can darken it, not change its hue.
- **N3. Moss reads as flat felt with a cut edge.** Shapes and faces (`B/RESULT-W1086.md` lines 9 to 13).
- **N4. Old-growth logs are soft:** about 235 dots a metre (`B/plans/PLAN-perf-trunks-fog-1219.md` line 224). Picture sharpness, W1114.
- **N5. The far backdrop differs between two launches of the same build** (3,416 dots; `B/RESULT-W1086.md` line 89). A measuring trap, not a look. The truth check masks it.

## Left out on purpose

- **Bark in coloured light** (the code way): memory, and a tone change to every trunk, his Douglas-fir standard included. Held as recipe R6 only.
- **Fixing the few brightness steps and the JPEG light (L8):** needs a re-bake or a re-save. Art is never saved again without his yes.
- **Old growth's floor moss (L3):** a look change in floor light. No card until he asks or picks it from a sheet.
