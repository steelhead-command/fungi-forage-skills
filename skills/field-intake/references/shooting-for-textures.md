# Shooting for textures: what makes a photo of Luke's usable

Written Sat 19 Dec 2026 (W1070). It feeds the shot list (`B/refs/shot-list/index.html`): when an intake turns out too soft or has no scale, the desk adds a shot ask there and says so in the reply to Luke.
Sources: local-materials (`~/.claude/skills/local-materials/SKILL.md`), forest-dressing recipe step 1 and its golden rounds, blender-to-phone's W63 notes, and today's measurements on IMG_2217. Every number marked [p] is a placeholder.

## The two uses, and what each needs

| Use | Needs | IMG_2217, the chat copy |
|---|---|---|
| **Look target** (colour, shade, how things meet the ground) | Even light. The thing in view. Any size. | Good. Used for this today. |
| **Texture source** (cut into a tile) | All of the list below, **and Luke's yes in words** for that file into that forest (V268). | No: no yes, too soft, no scale, filmed walking. |

**Where from, and into which forest (V409, 20 Dec).** Luke: "The texture files can be used both for Norway and Oregon because the ecotype is the same." His photos may serve both the Norwegian and the Oregon forests. Each still needs his yes for that file and that forest, and a photo of one species is used only for that species.

## Video, Object Capture and a ground photo (three lines)

The checked facts are held once in `capture-facts.md`; these three lines are the short form.
- **Video** is a film for the eye: squeezed, a little blurred, no depth. Fine as a look target. Poor as a texture.
- **Object Capture** (the app Reality Composer) takes many sharp stills from all sides, with the phone's depth sensor, and builds ONE 3D thing. Logs, stumps and rocks only; no whole trees (V403). It does not make a ground tile.
- **A ground or bark texture** comes from neither: flat still photos, straight on, in shade, overlapping.

## What makes a texture photo

1. **The original file, not the chat copy.** The chat shrinks a video to 720 lines and squeezes it hard; it also strips the place and the date. IMG_2217 arrived that way: no GPS, and its date tag is the upload time. AirDrop keeps the original.
2. **Straight down, from knee height.** A tile is flat. An oblique shot stretches the far side and cannot be tiled without smearing. Knee height (about 50 cm) shows roughly 60 to 70 cm of ground across a phone photo, which is the size of a tile.
3. **Something for scale in a corner.** A coin, a ruler, a knife, a hand. With it the true sharpness in px per metre can be printed. Without it the survey prints "no scale" and never guesses.
4. **Sharp enough for the surface it is for.** The game's own rates in new growth today: moss 4,096 px per metre (one repeat = 0.50 m), litter 1,024 px per metre (one repeat = 2.00 m). Under half the game's rate [p] the sheet says "soft, upscaled N times".
   - A 720-px-wide video frame would have to show no more than 18 cm of ground to match the moss tile, or 70 cm to match the litter tile.
   - A full phone photo (about 4,000 px across) from knee height gives about 6,000 px per metre: enough for both.
5. **Still, not walking.** In IMG_2217, 96 % of the frames score under half the sharpest frame. Stand, hold two seconds, then shoot. Photos beat video for textures; a video is fine for a look target.
6. **Shade or a grey day.** Hard sun bakes shadows into the tile, and they repeat. (The shot list already says this.)
7. **Three photos** of the same patch, so one is sharp.
8. **Nothing that repeats badly** in the middle: one big leaf, one cone, a boot tip. Either keep it out or keep it at the edge so it can be cropped.
9. **No people.** A person in frame means crop around, and a face means board use only.
10. **Say what it is, or "not sure".** A photo of one species is used only for that species. An unnamed cap stays unnamed until Luke names it.
11. **A colour card, or white paper, in the first photo.** Then the colour can be balanced from something of known colour, not guessed (`capture-facts.md` fact 1). One card photo for each patch and each change of light.
12. **Overlap.** A patch wider than one photo is shot as a grid of 9 photos [p], each overlapping the last by a third, so the photos can be joined. A log, stump or rock for a 3D model: walk round it with Reality Composer, or 30 to 60 overlapping stills [p] from all sides.

## What the tools print about a file

- `frame_survey.py`: a blur score for every frame of a video and the sharpest ones, at least a second apart. It compares frames of one video; it is not a sharpness in px per metre. With `--scale PX,METRES,"what"` it prints px per metre; without it, "no scale".
- `photo_match.py`: the colour of named patches against the game. This needs no scale and no sharpness: a soft frame still gives a true average colour.

## What goes wrong (from earlier work)

- Bark with the photo's own colour thrown away read as "lilac camouflage" (forest-dressing, golden round r1).
- Moss from one photo spread over a 1 m repeat blurred into felt (r1): the source was too small for the repeat.
- Three rounds of colour tuning never moved bark; one switch of source did (r2 to r4). So: flat for two rounds means change the source.
- Six sets cut from the field clips (W63, 8 Nov) came out 250 to 900 px, "video frames limit the size", and did not win a blind test.
- `make_maps.sh` smeared shadows on those sets; the road tiles with its own `tile_cut.py` (not made yet, W1074), continuation blend, never mirrored.

## The shot ask, as it stands on the shot list today

On the photo-walk page (`B/refs/shot-list/index.html`, not changed by W1148):
- **8. Ground, straight down.** Moss or litter. Knee height, a coin in view. For: floor.
- **Send originals, not chat copies.**

On the capture-day page (`B/refs/shot-list/ground.html`, new on Sun 20 Dec 2026, W1148; V401, V403, V409). It is a second page, so the photo-walk page keeps its eight lines:
- **Every shot:** still photos, not video. Shade or a grey day. First photo: a colour card or white paper.
- **1. Ground.** Moss or litter. Straight down, knee height. 9 photos in a grid [p]. Each one overlaps the last by a third. A coin in a corner for scale. For: floor.
- **2. Bark.** One tree. Say its name, or "not sure". Square on, 40 cm. 9 photos in a grid [p], with overlap. Ruler on the trunk. For: bark.
- **3. A log, stump or rock, in 3D.** One thing at a time. Walk round it with Reality Composer. Or take 30 to 60 stills [p] from all sides, with overlap. For: 3D model.
- **A recent Pro iPhone can do it. The app is Reality Composer. You install it. No whole trees.** Logs, stumps and rocks only.
- **Norway and Oregon:** your photos can serve both forests. Tell me where the forest is. I ask your yes for each photo and forest. A photo of one species is used only for that species. **Send originals, not chat copies.**

The check: `zsh B/tools/shotlist_check.zsh --gaps ground,bark,object --words "colour card,overlap,scale,shade,originals,still" B/refs/shot-list/ground.html`. A new ask on this page still has to fit one phone screen (34 px were spare on 20 Dec).
