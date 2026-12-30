# Ground layers: the picture under everything

**State: a trial on the Mac's drawing table for old growth, all three places, 28 Dec 2026.** [DONE HERE as a trial: `B/RESULT-W1291.md`, round 1 and 2] Luke wants it in the game (V667). Card W1294 makes the game's file now. Everything about speed, loading, mushrooms hidden and the phone is [OPEN].

## Why the old ground looked flat

- It was hardly a picture. 53,188 small cards, all with the same clump of needles 5.5 cm wide, lay two deep. From standing height one needle is 1.5 dots wide: they melt into foam.
- The ground under them was painted 5 to 7 times too dark.
- Its picture showed pale scraps like maple leaves, again every 2 m.

**So look at a new forest's floor first and ask what one really sees: the picture, or cards on it.**

## How it is made

1. **Model the floor, do not paint it.** 2 x 2 m from about 630,000 pieces in about six layers: hollows and rises, dark earth, crumbs, needles thick and thin, bark, cone scales, red-brown wood, twigs. All shapes come from our own script. No photo, no file from outside, so no yes for a file is needed. Which kinds, how large and how many: from the card. In old growth they stand inside the script and have to be changed there. [ONLY THOUGHT OUT for another forest]
2. **Look at it from straight above,** with its own shade between the pieces. It closes with itself on all four sides.
3. **Sixteen kinds of clump in place of one,** in the corner of the picture that held one: 8 sticks, 2 needles, 2 cone scales, 2 bark, 1 red wood, 1 moss.
4. **Take most cards away.** 11,753 of 53,188 stay, mostly on moss.
5. **Patches of 1 to 3 m,** lighter and darker, greyer and redder, lie in the stored light. That never repeats, so the 2 m picture does not show.
6. **Set the light under the cards** to the light the cards themselves had. Not darker.
7. **Compare the mushrooms' colours with the new ground** before you go on. In old growth they stand out as before or a little more: golden +2 %, white +4 %, blue +10 %. The first try was too dark and had to be made lighter.

## Commands (old growth's trial)

    BL=/Applications/Blender.app/Contents/MacOS/Blender
    zsh B/tools/macjob.zsh $BL -b -P B/sheets/W1291/tools/floor.py -- <out.png> <dots> <samples> [bed|card|twig0|needle0|...]
    # pack.py puts picture, clumps, light and patches into a copy of the forest file:
    #   <bed.npy> <card.npy, cells or -> <share of cards kept> <bed gain> <card gain> <out stand folder>
    # the settings that were chosen: HUE=.80,1.04,1.85 JQ=88 CALM=.36 CCALM=.22 VAR=.22  zsh try2.zsh r4 9.6 2.1 <views>

- `B/sheets/W1291/tools/cap.zsh <command>` stops a job over 1,500 MB. Use it. The first drawing took over 7 GB. In 64 tiles it stays under 880 MB.
- **`pack.py`, `draw.zsh`, `try2.zsh`, `pk.zsh`, `py.zsh` hold fixed paths** into a scratch folder that can vanish, and the name of old growth. `floor.py` holds none. They work for no other forest as they are.
- Their input: the forest file unpacked, its ground picture, clump picture and two light pictures.

## What it costs, counted

| | Old | New |
|---|---|---|
| Draw calls, sizes of the pictures | | the same |
| Picture files | 27.4 MB | 26.6 MB |
| Triangles that can leave the forest | | 82,870 |
| See-through layers, place 1, ahead / down | 8.1 / 6.5 | 5.9 / 2.6 |
| Place 2, down | 2.70 | 1.60 |
| Place 3, ahead / down | 8.69 / 5.75 | 5.39 / 2.03 |

**So it draws less and looks deeper.** That is why Luke's goal "most layers, least drawing" (V661) starts here. Time: two rounds in 1.1 hours.

## What failed or was left out

- **Relief like the bark's:** about 3 MB more and more work for each dot of ground. The painted shade gives the depth already.
- **A darker ground:** mushrooms stood out more than today. That is a help Luke does not want (V237, V518).
- **Clumps only sunk under the ground.** Fine for a trial. In the game they must really leave the file, or they cost memory for nothing. [OPEN]

## Then

- The new ground lies up to 1 cm lower than the cards did. **Every loose piece is laid again on it.**
- Hand the laying tool the new height of the ground. [OPEN: W1294, step 1]
- Mushroom feet: their stubs reach 7.4 to 8.9 mm under the bare ground; at 286 places the ground falls at most 3.7 mm within 8 mm of the foot. Count that again for a new forest (`B/sheets/W1291/tools/feet.py`).
- Things that hid under the cards show now: a few old sticks, two bark pieces. Look for them.
