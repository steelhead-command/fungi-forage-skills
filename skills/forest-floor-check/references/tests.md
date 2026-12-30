# The tests, their numbers, and the fault each one must catch

1. The twenty tests
2. The hint tests in full
3. Stops, and how each is measured
4. The real phone
5. Amounts against the card

From `B/PLAN-W1269.md`, parts 4.2, 7 and 8. Numbers in *italics* are those of old growth. For another forest they come from its card. One number does not: the level of the grey plates in test 2 belongs to the set.

**Red first, then green.** Plant the fault, see the test fail, take the fault out, see it pass. A test that never failed proves nothing. The builder writes all twenty. The checker plants the faults again.

Tools: **fc** = `W/tools/frame_cost`, on the Mac. **place** = `T/place.swift check`, on the Mac, no picture. **unit** = the game's own tests on the test phone.

**fc** and **place** read the forest file by themselves. They must change it first as the game does (`forest-floor-build/references/laying.md`, part 1), or they judge another forest. Let the builder show it: as many triangles as in the game.

## 1. The twenty tests

| # | Test | Pass | Tool | Planted fault that must turn it red |
|---|---|---|---|---|
| 1 | without the word the picture is today's | 0 dots different from the same build without this forest's floor files, 4 views: `v0`, `v0p-0.6`, `v0z80`, `g2.5` | fc | one piece left on |
| 2 | light by place: grey plates of 10 x 10 cm on a plain grid that knows no spot, on the floor that sets the light level (*needles, 35 plates*), drawn as copies, resting on their highest points and 2 mm more. **The plates wear the `paint_level` of the set (137 for `pnw`) in every forest that wears this set, and `plates0` gets the same factor.** Painted with the forest's own level, the difference would count twice: in the young forest a right floor would give 0.89 | each within 3 % of the same plate in a plain colour worked out from the light picture (`plates0`); their mean 0.95 to 1.09 of the bare floor round them | fc | north and south swapped |
| 3 | brightness only: the plates on moss (*17*) | red, green and blue within 3 % of each other | fc | full-colour light |
| 4 | the bend for strong sun | the floor's own numbers | unit | knee at 1000 |
| 5 | shade is see-through and as strong as planned: four cones, with and without shade, the middle value along the whole outline | from 0.5 m: at the edge 33 to 45 % darker; 4 mm out within 5 of what the formula gives (*open fir cone 26, worn 19, open hemlock cone 19, half closed 12*); one height out under 2. From 1.5 m: 20 to 31 at the edge | fc | threshold put back |
| 6 | picture uncompressed | the graphics chip holds 5.6 million bytes more, within 0.3 million. Divide by a million, not by 1,048,576 | fc | loaded with the standard choice |
| 7 | triangles and draw calls, every look of the list from `floor_plan.py --looks`, at each standing place | never over the card's limit *23,800*; at most 40 calls, 50 for a whole floor; in ordinary looks the limit works in at most 1 of 100 | place | the limit switched off: the corner goes over |
| 8 | nothing missing at the edge of the view, 72 directions | 0 dots different from drawing everything, limit off in both | fc, at most 24 views in one go: 144 pictures at once hold 1.8 GB | margin of -10 degrees |
| 9 | seat, by kind | the four lines below | place | `--spoil lift`: each lifted piece is named |
| 10 | shade follows the floor, each kind by itself | at most 12 % of its area under the floor, at most 8 % more than 3 mm above it | place | `--spoil low`, `--spoil ovals` |
| 11 | own tree | every piece within its distance on the card | place | `--spoil even` |
| 12 | same round every spot | part 2 | place, unit, a small script | `--spoil some` |
| 13 | nothing hidden, at every spot *357*, from the standing place and in the close look | 0 dots of a pink mark lost, three rounds: all pieces near, all middle, all far. Leaves flicker: count eight times with and eight without, by turns. Lost = the two ranges lie apart. A few dots at one spot: lay again with 500 sight lines to each spot instead of 120, never with another seed | fc, the way of `forest_air_mac.zsh hiding` | one piece laid in the way |
| 14 | a change of shape does not show | the three lines below | fc | middle shapes 20 % thicker; near cone 10 % lighter |
| 15 | two surfaces in one place | no dot that flickers belongs to a piece or a shade sheet | `ties.swift` | a second plate in the same place, turned and darker |
| 16 | 50 forest changes | no piece left behind | unit | one kept |
| 17 | no piece can catch a finger | none has a `CollisionComponent` or an `InputTargetComponent` | unit | one piece with both |
| 18 | the ground at a mushroom's foot, ten spots from straight above | 0 dots different within 4.5 cm, with and without pieces | fc, views `q<n>a90` | a clump 3 cm away |
| 19 | the other game | no file, no error line, 0 dots different | its own build and tests | the switch without its game check |
| 20 | same input, same output, in the folder that holds no list of mushrooms | same bytes; checksums of forest file and card as written in the forest's JSON | place | seed from the clock |

**Test 9.** Measured against the highest thing under the piece that is lower than its middle line. (1) Cones, flakes, wood, clumps: the plane of the row lies the card's `sunk` under the best plane, within 1 mm. (A new cone over an old lump: against the bare floor without the lump, *a quarter* down.) (2) Cones: no gap over 3 mm along the lowest line in the middle 70 % of the length. Flakes, wood: none over 3 mm under the two long sides. Clumps: touch within 1 mm. (3) Twigs, sticks: 15 % of the thickness in the ground somewhere, no gap over 3 mm. One that lies over another piece: touches within 1 mm on both sides of its middle or right under it, and no gap over twice that piece's height + 3 mm. (4) 70 % of a twig shows, 60 % of a long stick.

**Test 14.** At 1.8 m, near against middle, smallest, normal and largest size, three views: 95 of 100 outline points within the line of `pieces.md` in mm x 1.26 x the stretch in length + 0.5 dots; covered area within 10 %; mean colour within 7 of 255. Middle against far at 3.5 m: colour within 7.

All these lines were tried by sums on the real floor of old growth [plan 8.2]: a right floor passes, the planted fault fails. No finished floor has been through them.

If a double-layer audit runs over the forest: the shade lies 1 to 2 mm over the floor on purpose.

**Test 14 is not the last word.** On the way back from a mushroom some pieces change at about 1.2 m. There the same difference is half as large again. The slow film decides (step 9).

## 2. The hint tests in full

| Proof | Pass |
|---|---|
| It cannot know: the laying tool runs in the folder with its six files, without the list of mushrooms | it runs, same bytes as in the full project |
| A gap means little: throw 400 chance points on every square metre of open floor. A point is a chance gap if it keeps all four rules of a spot. Two count as two if they are 16 cm apart. Count standing (without thin twigs and clumps) and close by (with them), each apart | chance gaps and twins together at least 7 for every gap at a spot, and at most 1 square metre in 5 with fewer than two chance gaps |
| Same round every spot: `place` lays 20 floors in scratch, with 20 fixed seeds, and counts the pieces within 30 cm of every spot and of its own twin, by the spot's number alone. A unit test deals 50 games and says how often each number is taken. A small script joins the two. So the laying tool never learns which spots are taken | taken spots against their own twins, empty spots against their own twins: both ratios 0.9 to 1.1. No middle of a solid piece within 12 cm of any |
| Nothing is hidden: a pink mark 7 cm wide at every spot, its dots counted without and with the pieces | 0 lost, everywhere |
| A stranger cannot guess: two fresh helpers, 60 close pictures each without mushrooms, 30 of spots, 30 of twins, and they say which is which | together at most 70 of 120 right |

The pictures of the last two rows are never saved in the project and never sent. Delete them after the count, and say so in the answer. Prints hold numbers, never a place.

**How sure these are** [worked out, not tried on a floor]. Same round every spot: red by pure luck in 0 of 4,000, and a real difference of 15 % is caught in 99 of 100. The stranger: red by pure luck in 3 of 100. One who really sees it 2 times in 3 is caught in 97 of 100; one who sees it 6 times in 10 only in 61 of 100. Say that in the answer.

*Chance gaps in old growth on made-up floors:* standing 6.5 on a square metre; close by 3.4 on needles, 4.1 on moss.

*Where there are many spots the line gets tight* [worked out]. The patch has 0.43 spots on a square metre. The whole floor at standing place 1 has 0.67, and there the sums give 6.0 to 7.5 gaps for every gap at a spot. The pass is 7. Too few: 30 needle clumps on a square metre instead of 40, then plan, lay and count again. The young forest has about 7 gaps on a square metre against 0.2 to 0.3 spots, so a gap tells nothing there.

## 3. Stops, and how each is measured

| What | Stop | How |
|---|---|---|
| Triangles on top | the card's limit *23,800*. New growth *15,100* | test 7 |
| Draw calls on top | 40 for a patch, 50 for a whole floor | test 7 |
| Memory on the Mac | +12 million bytes for a patch, +18 million for a whole floor | `frame_cost memory`, `nofinds+floor` and `nofinds` |
| Time a picture on the Mac | +0.3 ms in any view: `v0`, `v0p-0.6`, `v0p-1.2z80`, `v0t90`, `v0p-0.6z20`, `g2.5`, `g2.5t180` | `frame_cost time`: middle value with, less middle value without. This stop has no measured link to a phone |
| Writing the list of drawn pieces | 0.2 ms | `frame_cost list`, 1,000 times in `g2.5`, middle value |
| Test phone | 1 picture a second lost, or 2 more slow pictures in 100. Slow = took over 25 ms | the game's notes, three minutes with, three without |
| First forest opens | +0.2 s | `tapToShown` in the game's notes, three starts with, three without, middle value |
| "Play" on the start screen | 0.1 s later | `appStart` in the same notes |
| App size | +10 MB for a patch, +25 MB for the whole floor of both Oregon forests | the built app |
| Mean light of the whole picture | 3 % either way | `frame_cost still`, mean as light, the first five views above |
| Lightest 1 cm patch on a piece | light level 190 | the picture of the set |
| A dot on a piece | under 30, or over 240 | the picture of the set |

## 4. The real phone

One install, about 20 minutes. In that build the pieces go on and off by themselves, a minute each. The change comes right after the game has written its line for the minute, so no sample sees it.

**First, the forest without the floor.** Its pictures a second and its memory stand on the card (`phone_pictures`, `phone_memory`). *Old growth: 58.0 to 58.1, and 1.2 to 1.3 GB.* If the card says "not found", the minutes with the pieces off give them. A forest that runs under 56 without the floor gets no floor on that phone.

1. **Pictures a second,** on against off. The game takes a sample of 3 seconds in every minute, and also counts all pictures and the slow ones of the whole minute. **Stop: more than 2 a second fewer than without, and never under 55.** *Old growth on Luke's iPhone 17 Pro: under 56 in any sample.*
2. **Memory** in the third minute. **Stop: more than 0.05 GB over the highest value without.** *Old growth: over 1.35 GB.*
3. Warmer with pieces on than off?
4. Do thin twigs shimmer on the real screen?
5. How long does the first forest take to open?
6. Ten minutes of real play: does it hold?

Any other phone starts at "not checked", and the pieces stay off there. **A phone measured in one forest counts only for that forest.** **A whole floor needs its own turn on the phone,** also when the patch passed: it draws more. A phone's name is what the notes write: graphics chip and screen in dots. No number exists for any phone but Luke's.

## 5. Amounts against the card

- **Whole patch, each kind:** laid pieces within 12 % of **amount on the card x open floor**. Open floor = the floor near enough to its tree (where the card says half, it counts half), off the logs, not at a trunk, not too steep, thinned at the edge. The laying tool prints it for each kind. Check that number for one kind yourself. For a kind with fewer than 50 pieces: within 6 pieces. Without the open floor in it this test goes red on a right floor: in a spruce forest only about eight tenths of the ground can be near enough.
- **Ten squares of 1 x 1 m seen from straight above,** none of them named by place: each holds between half and twice the card's sum of solid pieces x its open floor. The floor is made uneven on purpose. [ours]
- **Even spread must fail:** for each kind, measure the distance from every piece to its nearest neighbour. Divide their spread (standard deviation) by their mean. **Under 0.2 = a grid, fail.** Tried with made-up points on 26 Dec 2026: strewn by the laying rules 0.28 to 0.55, a grid 0.05. [ours]
- **Sizes:** every row holds the piece's real size. All lie between the card's `low` and `high`, and every stretch inside the table of the plan (2.7).
