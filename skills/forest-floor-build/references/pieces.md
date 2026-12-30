# Pieces: shapes, levels, picture, colours

[DONE HERE for the set `pnw`, 27 Dec 2026: `B/RESULT-W1269-WOOD.md`, `B/RESULT-W1269-CONES.md`]. 27 shapes, 2,008 triangles, one picture of 1024 x 1024. **It serves every forest with Douglas-fir and hemlock.** Other trees need their own shapes. [ONLY THOUGHT OUT for a second set]

1. Rules for every piece
2. Levels and reach
3. Recipes
4. Bake and paint
5. The one picture
6. Colours
7. Commands
8. What failed

Where a line says "worked out" or "ours", it is a rule that nobody has measured.

## 1. Rules for every piece

1. Solid, not a flat card, if it is thicker than 2 mm and seen closer than 1.2 m.
2. True size, from the card, within 5 %. Units in metres, long side along x, resting plane at height 0. All three levels rest on the same plane. **Every shape carries `size`:** length, height and width of the near shape it was made for, **as its recipe says them,** tongues left out. Not measured on the finished shape: a twig is bent or has an arm. A clump has its needle's length as length and width, and its height is never stretched. The game stretches it from there to each piece's real size (plan 2.7). So one simple shape can serve two near ones.
3. Bumps over 3 mm are shape. Bumps under 3 mm are picture.
4. Three levels, near, middle and far, with nearly the same outline, covered area and average colour. **Area:** within 10 % of the near one's, the mean of three views (straight from above; from 35 degrees up, from the side and from the end). **Outline:** from above and from the side, tongues left out, 95 of 100 points of the simpler shape lie within this of the near one:

| Kind | Middle | Far |
|---|---|---|
| cone from 4 cm | 3 mm | 4 mm |
| small cone | 2.5 mm | 3 mm |
| thick twig | 1.5 mm | 2.5 mm |
| flake | 4.5 mm | 7 mm |
| wood | 4.5 mm | no far shape |

   Measured on quick shapes for old growth, not on finished ones. For another size: in step with the length [ours]. **Make a simple shape a little larger than the near one:** a body with few sides is thinner than a round one. 1.05 to 1.4 times fitted, by kind (plan 2.4).
5. About 30 screen dots a triangle or more. Smaller triangles cost more than they show.
6. Bends and arms lie flat, in the plane of the floor. So a piece rests on its whole length.
7. Same seed, same shape.
8. Make a detailed shape first (a cone 200,000 triangles, the rest 20,000 or more), then the simple ones from it.
9. Closed shapes. Open are only: needles below, the far lid below, far twigs at their ends, rotten wood below. So nobody ever needs a picture for those sides. A cone's tongues and stalk are single sheets lying on it.

## 2. Levels and reach

The rule is code: `W/Kit/Sources/Engine/FloorChoice.swift`. In short, in seen distance (metres x the zoom number):

| Level | When |
|---|---|
| near | under 1.2 m |
| middle | under 3.5 m |
| far | under 6 m |
| not drawn | beyond the piece's own reach |

**Reach** in metres = 22.7 x size in cm / wanted dots, at most 6, less 0 to 0.7 by chance.

| Kind | Which size | Wanted dots |
|---|---|---|
| thick twig | thickness | 2 |
| cone from 4 cm long | thickness | 6 |
| cone under 4 cm | length | 7 |
| flake, wood | length | 12 |
| long stick | no reach: always drawn | |
| twig thinner than 2.5 mm, needle clump | near shape only, 1.2 m less 0 to 0.15. They grow and shrink, never pop. No shade | |

**What was built** (`W/FungiForage/Resources/FloorPieces/pnw_shapes.json`):

| Kind | Triangles near / middle / far | Shapes near / middle / far |
|---|---|---|
| thick twig | 72 and 70 / 24 / 12 | 2 / 2 / 2 |
| thin twig | 48 / none / none | 2 / 0 / 0 |
| long stick | made by the laying tool | each its own |
| Douglas-fir cone | 396 and 322 / 48 / 30 | 2 / 2 / 2 |
| hemlock cone | 190 and 194 / about 20 / 8 | 2 / 1 / 1 |
| bark flake | 70 and 66 / 20 / 6 | 2 / 2 / 1 |
| rotten wood | 96 / 28 / none | 1 / 1 / 0 |
| needle clump | 50 / none / none | 2 / 0 / 0 |

A slim cone, over 3 times as long as thick (spruce): `floor_plan.py` counts 498 / 60 / 30. That is a number to count with. Nobody has made one. [ONLY THOUGHT OUT]

## 3. Recipes

The exact forms are code: `T/shapes.py`, `T/cones.py`. This table is the short form.

| Recipe | How it is made |
|---|---|
| `twig` | the near shape is never straight: it bends 12 degrees at 60 % of its length and 6 degrees the other way at 30 %. Thinner at one end. Two knots, one slanted broken end. A second shape has a fork at 55 %. Near: 6 sides, 5 lengths. Middle: 3 sides, 3 lengths. Far: 3 sides, 2 lengths, open; the forked one keeps its arm. Ends closed on near and middle |
| `twig`, thinner than 2.5 mm | light zigzag, 3 or 4 sides, 5 lengths, near only |
| `stick` | made by the placing tool on the floor itself: 5 sides, a cut about every 12 cm |
| `cone` | scales on a spiral of 137.5 degrees from one to the next. The number and size of the scales come from the card. Each is spoon-shaped, with a sharp rim, standing out 35 degrees (open) or 15 (worn), largest in the middle of the cone. Near: a closed body with rings, then as many scales as the triangles allow, 6 triangles each. Middle: a body whose rings step in and out by 3 mm. Far: a closed pointed body with 5 sides and 3 rings. Two ages: open and new; worn, with scales missing |
| `cone`, Douglas-fir only | from under each scale a flat tongue with three points, the middle one twice as long, 4 to 7 mm past the scale |
| `flake` | broken outline with 9 or 10 corners, bowed by 4 mm, the outside in two or three paper-thin steps. Middle: 6 corners. Far: a lid with 4 skirts |
| `wood` | split along the grain, square broken ends, soft corners, open below. Never over 5 cm high |
| `needles` | 10 needles, crossed, not a star. One or two rise by 3 to 6 mm. 5 triangles a needle, open below. New and old needles mixed, as the card says |
| `leaf`, dead frond | a trial: `leaves.md` |
| `stone`, `moss` | **no recipe yet.** Flat moss cards failed here before (W1128) |

**Spruce cone and spruce needle: no recipe.** What is missing stands in `second-forest.md`.

**Moss with height: no recipe.** Moss stays the flat floor picture. Say it openly to Luke. Do not fill it with cards.

A new recipe is new work in `shapes.py`. It gets its own line here, with its triangles, before it is used. On the card `recipe_state` then goes from `none` to `written`, and to `built` only after it was made and passed.

## 4. Bake and paint

Cycles, "Selected to Active", detailed to simple, 256 samples, cage 2 mm out, rays 4 mm at most. Four masters for each shape, PNG with 16 bits, kept out of the app: colour without light; crack shade (reach 5 mm, the piece alone); sky shade (the piece made white, 0.8, on a grey floor that gives back a quarter, even white sky, no sun); height, for checking.

*Check:* seen from above the lightest twentieth of the sky shade is 0.9 or more; the underside has at most a third in the mean. Expected in the mean [worked out on quick shapes, never baked]: a twig's top 0.95, a cone's top 0.8.

**With a photo** (`made_from` on the card is not empty): turn it upright by its own mark first. Divide each part by its own brightness blurred over 3 mm, then give it the card's colour. The fine marks stay, the sun of the photo goes. Each scale gets one of several photo parts, mirrored or not, and up to 6 % lighter or darker by chance.

**Without a photo, or with one that is too coarse** (the bark photo has 7 dots a cm, so the flakes of old growth), the grain is painted by script in the card's colours [ours, never drawn]:
1. Ground: the card's colour, with slow patches of 1 to 3 cm, up to 6 % lighter or darker.
2. Twigs, sticks, wood, flakes: lines along the grain, 2 to 4 dots wide, 3 to 8 apart, 60 to 300 long, wavering by 1 dot, 10 to 20 % darker.
3. Flakes also: 2 to 4 cracks across, 2 dots wide, 35 % darker, a lighter rim along each paper-thin step.
4. Scales of a cone: 10 % lighter toward the rim, a line of 1 dot along the rim 20 % lighter, fine lines from stalk to rim 5 to 10 % darker, a dark gap under each scale.
5. Then crack shade and sky shade, as for the others.

Look at one twig, one flake and one cone in a close look before the rest is painted.

## 5. The one picture

- One picture for a set, 1024 x 1024, 8 bits, red green blue, no see-through channel, PNG. 5.6 MB in the phone with its small copies, **uncompressed**. Its name starts with the set: `pnw_atlas.png`.
- Dots a cm on faces one sees: near 25 to 56, middle and far 13 to 38. A close look can show 35 to 52.
- The outer 16 dots of a box repeat its border; 8 in a box with a side under 200. Bare places between take the colour of their neighbour.
- Middle and far wear the near one's box or a view made from it: straight-on pictures of the finished near shape, one from above, one from the side. So the colour should not change when a shape changes.
- Final colour = colour x (half + half of the crack shade) x sky shade, multiplied as light ((value / 255) ^ 2.2, then back), and nothing under 30: lift deep gaps to 30.

**The boxes of the first set** stand in the plan, part 2.5. **A new set gets its own table** [ours]:
1. For each near shape add up the faces one sees, in square cm. A box needs that area x (wanted dots a cm)^2 / 0.7. Wanted: cones and needles 38 or more, twigs and flakes 34 or more, wood 25 or more.
2. Long things get a long box: length x wanted dots, once round x wanted dots. A long stick or twig may repeat its strip, every second one mirrored.
3. Cones first, in square boxes. Then flakes, twigs, wood, small cones. Views for middle and far last, half as sharp.
4. All corners of boxes on whole multiples of 16.
5. If it does not fit, lower the wanted dots of wood and sticks first, never of the cones.
6. `atlas.py` must check: no box over another, all inside the picture, at most 95 % full. (Not written yet. Until then a second helper adds it up.)

*Check:* no dot under 30 or over 240; no patch of 1 cm over 190; seen from straight above a cone keeps 0.7 to 0.9 of the light it had before the two shades [worked out on quick shapes].

## 6. Colours

How a photo becomes a colour: `forest-floor-facts/references/where-to-look.md`, part 6.

- They come from the card, one entry for each part, with its light level.
- A set is painted for one floor level: the `light_level` of the card it is painted from, 137 for the first set. It is written into the set as `paint_level`. In another forest with the same set the **game** multiplies the light by (that forest's level / `paint_level`) ^ 2.2. Nothing is painted twice.
- Wet things are dark (light level 45 to 80), dry bare wood is light (150 to 170). Both lie side by side on a real floor.
- Never: bright yellow or orange, anything like snow, anything round, pale and smooth, anything on the card's `never` list.
- **No colour on the card:** the step stops, and `ready` names it. Ask Luke for a photo. It waits until he has given one and said yes to it. No answer is no yes. Never take the colour of another card. Never paint one from memory.

## 7. Commands [DONE HERE]

    PY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13
    cd T
    $PY -E -P shapes.py ../../FungiForage/Resources/FloorPieces       # all shapes and the set's files
    zsh <this skill>/scripts/bake_wood.zsh ...                         # twigs, flakes, wood, needles: 1 min 40 s
    python3 cones_parts.py <folder with the photos> <scratch>/parts    # cone scales out of the photos: 15 s
    python3 cones_layout.py                                            # 20 s
    zsh <this skill>/scripts/bake_cones.zsh ...                        # each cone 1:50 to 2:45 min
    python3 cones_masters.py <scratch>/raw ../../Art/floor_pieces/masters
    python3 cones_test.py; python3 shapes_test.py; python3 atlas.py

Use plain `python3` for the cones, not `python3 -I`: they need numpy from the user's folder. How the real cones were made, step by step: `W/Art/floor_pieces/CONES.md`. The bent light twig, made on 29 Dec: `B/sheets/W1269/twig-bent`, on `ls/ground-13`.

**Two helpers side by side, wood and cones, needed about 2.6 hours for everything.**

## 8. What failed [DONE HERE]

- **Colours judged on grey.** Right there, cold and dark on the needles. Judge on this forest's floor.
- **Photo colours taken as they are.** They were Display P3 with a blue cast. Luke's front desk then took the photo's own colours over the plan's.
- **Bake rays shorter than the deepest furrow** (6 to 9 mm): the furrows stayed light.
- **Crack shade too wide.** A quarter of a scale is the right reach.
- **One view for simple shapes.** The simple ones need a picture from above and from each side.
- **Twigs with sawn ends, flakes with even outlines.** Ends broken with splinters, outlines uneven, two flakes with two outlines.
- **A clean piece on dirty ground.** A little litter painted on it makes it look lain.
- **Worn cones went black** at distance: light lost twice, by the picture and by the shade.
