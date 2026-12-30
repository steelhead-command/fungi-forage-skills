# Where to look, how to turn units, what the rules are

1. Sources, by forest
2. First numbers for other forests
3. Units
4. Free files and their licences
5. Rules for where things lie
6. From a photo to a colour

All of it comes from `B/RESEARCH-W1269-SWEEP.md`, part 3 and part 6, unless marked. Numbers in part 2 are a start. **Look each one up again before it goes on a card.**

## 1. Sources, by forest

| Forest | First look here | Good for |
|---|---|---|
| Any forest in North America | [Digital Photo Series](https://depts.washington.edu/nwfire/dps/): 470 measured sites, raw tables to download | needles, moss, sticks, logs. Counts by site. Weights are in pounds an acre, depths in inches. -3 means none, -4 a trace |
| Any, for a first idea | [fuelbed cards](https://github.com/USEPA/piletool/tree/main/density/fft), 413 of them | cover and depth. An expert's card, so `estimated`. Some hold numbers above their own highest |
| Norway | [Sommerfeltia](https://www.nhm.uio.no/forskning/ressurser/publikasjoner/sommerfeltia/) volumes 16, 22 (spruce), 25 (pine) | moss, humus, which plants. Look for "Environment" under each site type |
| Finland, spruce, pine, birch | [litter fall, 34 stands](https://zenodo.org/records/5722948) | grams of needles, twigs, bark and cones in a year. Codes are explained on the page. We quote numbers, no file goes into the game |
| Sweden | [forest statistics](https://skogsstatistik.slu.se/) | plants on the ground, dead wood |
| Cones, Britain | [Forest Research FCRN023](https://cdn.forestresearch.gov.uk/2016/05/fcrn023.pdf) | new cones on a square metre in a poor, middle and rich year |
| True sizes, all conifers | [Gymnosperm Database](https://www.conifers.org/) | cones, scales, needles, bark, height. Often no width for the cone |
| True sizes, leaf trees and conifers | [Trees and Shrubs Online](https://www.treesandshrubsonline.org/) | leaves, catkins, nuts. For conifers cones with their width, and needles |
| Sticks by eye | [Photoload pictures](https://nrfirescience.org/node/11128) | how a weighed amount looks from above |
| Best of all | Luke's own photos from that forest | colours, clutter, what lies on what. A ruler or a coin in the picture gives the size |

## 2. First numbers for other forests

Low / typical / high. "Stand-in" = from a similar forest elsewhere.

| Forest | On the ground | Sticks, metres on a square metre (to 6 / 6 to 25 / 25 to 76 mm) | Things |
|---|---|---|---|
| Scots pine heath | needles 1.5 / 2.0 / 3.0 cm, soft layer 5.5 cm; on rock lichen and bare humus, almost no moss | 16 / 1.1 / 0.2, stand-in jack pine | new cones in half a year 1 to 5, 7 to 9.5 or 21 to 33 a square metre; by weight about 7 times more bark flakes than under spruce |
| Birch | leaves on 95.5 %, moss 12.5 %, stand-in Alaska | 22 / 1.7 / 0.5, stand-in | no count of bark curls or catkins found |
| Beech | leaves 1.0 / 2.5 / 3.3 cm on 65 / 96 / 99 %, almost no moss, stand-in American beech | 15 / 3.0 / 0.4, stand-in | about 355 nuts a square metre in a rich year, about 18 in others; husks rot very slowly |
| Mixed beech, oak and pine | litter 94 %, moss 2.5 %, bare soil 1.5 % | not found | dead wood 10 cubic metres a hectare lying, 12 standing |
| Young dense conifer | needles 74 to 84 %, moss about 20, 25 and 60 % | not found | rotten stumps 1.5 on 10 x 10 m |
| Burnt | light fire: over half the litter stays; severe: 0 to 20 % | normal amount times 0.5 / 0.25 / 0.05 after a light, middle, severe fire | charcoal in tight clusters, never even |

Finland's raw table, added up by us on 26 Dec 2026, four old spruce stands: twigs 20.5 / 32 / 55.5, cones 21 / 26.5 / 51.5, bark 2.1 / 3.9 / 8.8, needles 140 / 161 / 206 grams on a square metre a year.

## 3. Units

| From | To | How |
|---|---|---|
| pounds an acre of sticks | metres on a square metre | `facts_check.py sticks POUNDS thin`, `middle` or `thick`. Formula and wood weights: [fuel handbook, 1982](https://cfri.colostate.edu/wp-content/uploads/sites/22/2020/01/int_gtr129.pdf) |
| pieces an acre | pieces on 10 x 10 m | `facts_check.py logs PIECES` |
| kilograms a hectare | grams on a square metre | divide by 10 |
| inches | centimetres | times 2.54 |
| grams of cones a year | cones a year | divide by the weight of one dry cone, and flag it `estimated`. It goes into `fall`. Say what was weighed: one cone, or the catch of a trap |

## 4. Free files and their licences

1. Start at [3Dassets.one](https://3dassets.one/) with "Public Domain Only". Then Commons, Poly Haven, ambientCG. For pressed plants with a ruler on the sheet: GBIF, inside the museums' data.
2. Open **the file's own page** and copy the licence words. Read the licence of the picture, not of the record round it.
3. Usable: CC0, or public domain. Not usable: CC BY and every other one, "CC0 with restrictions", a shop's own terms on top (BlendKit), a licence that reads two ways.
4. A page that refuses tools: do not try to get round it. A person opens it.
5. Put it on the card as `not asked`. Luke says yes or no for each file, for one forest and one use. Before his yes nothing is loaded into the game. No answer is no yes. V409 lets textures serve Norway and Oregon alike, but the yes is still asked for each file and each forest.
6. Traps met so far: a record marked CC0 whose picture is CC BY; a copy of a paid game's art with a CC0 file beside it; three museum sheets filed as Norway spruce whose labels say red spruce.
7. No CC0 model of a Douglas-fir, hemlock, spruce or Scots pine cone was found. Our own script makes them.

## 5. Rules for where things lie

Write on the card which of these hold, and how strongly. The strengths below are where to start. What stands on the card counts.

| Rule | Number, if any | Where it is known from |
|---|---|---|
| Needles gather at the trunks | none that is strong. It goes in through `near_trunk` of the needle clump | Norway, spruce and pine |
| Moss is thin at the trunks and closed in the gaps | none. No laying rule: the moss is part of the flat floor picture | Norway, spruce. Weaker in wet coastal forest |
| Leaves bank up on the uphill side of a log | up to 11 times the average, the highest value seen. Use clearly less | one study, summary only |
| Hollows hold more | soft layer 11.2 against 6.7 cm. For loose pieces we take 1.5 times, a guess | wide comb |
| Things gather along logs | 2 times within 20 cm, a guess from Luke's photos | plan 4.1 |
| Beech in windy places: a bare ring round trunks and stones | none | one study, summary only |
| Cones sink with age | near Oslo 2.5 cm under the green moss after 9 years | Hågvar 2016 |
| Moss covers a fallen log | 11 to 19 years | Oregon coast and Cascades |
| Young trees stand on logs | 94 to 98 % on the wet Pacific coast | Oregon |
| Birch leaves smother moss | none | Alaska |
| Stones by distance: plenty under 1.6 m apart, some 1.6 to 5 m, few 5 to 16 m, single 16 to 50 m | as said | Swedish terrain scheme |
| Trees decide first, then stones, then plants, then litter | order only | two makers of game forests |
| Never spread evenly | clumps, and bare gaps between them | everywhere |

**One rule stands over all of them:** where a mushroom stands plays no part. These rules use trees, trunks, logs and hollows only.

## 6. From a photo to a colour

Tried as sums only. No floor was painted this way yet.

1. **The photo:** even shade, no sun flecks, the thing lying on its own floor. Write down whether it is wet or dry. A card needs both if both lie there.
2. **The thing:** three patches of 40 x 40 dots, away from edges, shine and shadow. Take the middle value of all their dots, for red, green and blue.
3. **The floor beside it:** the same, on needles within a hand's width of the thing. `facts_check.py level R G B` gives its light level.
4. **Move it to the game's light:** `facts_check.py paint R G B PHOTO GAME`. PHOTO = level of the floor in the photo. GAME = `light_level` of the card. It multiplies the three stored numbers by GAME / PHOTO and prints the colour and its level for the card.
5. Write the photo's id into `off`. It needs Luke's yes for this thing. A photo that was only looked at gives no colour, and a gap stays a gap.
6. Flag: `measured` if it is Luke's photo of this forest, `stand-in` if another forest, `estimated` if read by eye off a figure.

*Example.* A cone scale of 120, 100, 80 beside needles of level 110, for a game floor of 137, gives 149, 125, 100, level 129.

**How light a whole picture is:** make every dot light first, (value / 255) ^ 2.2, red x 0.2126 + green x 0.7152 + blue x 0.0722, take the mean of all dots, then back: 255 x mean ^ (1 / 2.2). The plain mean of the stored numbers is wrong: 124 instead of 137 for the needles of old growth. The game may tint its floor (`GroundBlend.swift`), so look at the floor **as the game draws it** too. In old growth the picture has 137 and the game draws 136, so we paint for 137. If the two are more than 3 apart, the drawn one counts [ours].

**Two forests, one picture:** the colours on a card are written for that card's own `light_level`. A picture is painted from one card, and its level goes with it (`paint_level`, 137 for the first set). In another forest that shares the picture the game multiplies the light by (that forest's level / `paint_level`) ^ 2.2 (plan, part 3). New growth's needle picture has 130 (130.2; the same sum gives 136.3 for old growth [a reader's measurement, 26 Dec 2026]). How light the game draws that floor is not measured yet.
