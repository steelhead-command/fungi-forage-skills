---
name: fungi-forest-stand
description: "Builds ONE Fungi Forage forest stand in Blender (headless, Blender 5.2) for the hunt's panorama views: the stand's photos and the game's own stand layout (trees where finds hide) -> the ecotype tree kit (Nordic: Scots pine, silver birch, beech, Norway spruce; Cascade: Douglas-fir, western hemlock, western redcedar, red alder, bigleaf maple; Silver fir: Pacific silver fir, noble fir, plus snow) -> one quick look-test view -> the render beside the 3 closest stand photos -> the blind realism critic -> a 2x zoom render of the same scene with its zoom check and the finds' anchor points -> Luke's stand gate in night-run-mini/stand-gate/<stand>/ -> 3D mushrooms placed in the stand for one close shot. Use whenever anyone wants a forest stand, viewpoint, ecotype kit, tree species, snow version or forest backdrop built, re-lit, matched to photos or judged, e.g. 'build pine ridge', 'look test for alder creek', 'the noble fir looks wrong', 'put the chanterelles in the spruce forest', even without saying 'forest builder'. Not for the 3D mushrooms themselves (fungi-mushroom-builder), the photo library (PLAN 6a) or wiring panoramas into screens."
model: opus
effort: medium
---

# fungi-forest-stand

One call = one stand (a zone in `Content/maps.json`). PLAN.md section 6b. Grown from what built the Spruce and moss
forest (`Art/forest/f1-pano/crisp_forest_pano.py`, `Art/forest/kit.py`, `clay_kit.py`) and the blender-render skill.

`S="$HOME/YOUR-FOLDER/Mushroom-Game/app/.claude/skills/fungi-forest-stand/scripts"` (quote it; in a
worktree use that worktree's path). `BPY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13`
(numpy + OpenImageIO, no window, no GPU: for pair.py). Builds go to `Art/forest/stands/<stand>/` (`<stand>_snow/` for
snow).

## Rules (Luke's; never relaxed)
- **No invented tree or fungus facts.** The only sourced tree facts are the tells in `Content/trees.json`, quoted per
  species in `species.py`. Every height, radius, hex, density and light number is a drawing choice, marked [p]. A new
  botanical claim needs a quoted source in LESSONS.md first.
- **Photos:** Luke's own (`photo-library/_luke-inbox`, filed into the stand folder, author Luke) rank first. Look-only
  photos (CC BY / BY-SA, or no ledger row) are only looked at: never a texture or a `local-materials` input. NC / ND
  photos are left out. Only `use: texture` photos may become textures.
- **Luke's Nordic set (30 Oct):** `photo-library/nordic_woods/spruce_moss/luke_1030_*.jpg` (8: spruce wood, moss carpet,
  wood sorrel, ferns, 1 panorama; own, texture). For EVERY Nordic woods stand they are the moss-floor and ground
  reference (textures + critic refs, added to the 3 closest photos); for spruce_moss and its 2x pano they are the
  critic's first references.
- One heavy job at a time: every Blender run goes through `run_heavy.zsh` (fungi-game-check `lock.zsh` + `freeze_guard.zsh`:
  stops the job if swap passes 2 GB or memory pressure is critical). `BUSY` (75): wait, `FGC_WAIT=<minutes>`. `GUARD`
  (76): close something, re-run once, then report. Never start a second Blender. No xcodebuild here.
- A Blender run that may pass 270 s (look test, close shot): start it with Bash `run_in_background`, wait for the notice.
- Read only: `App/`, `GameCore/`, `Content/`, `Art/forest/` (the Spruce and moss files). Write only in
  `Art/forest/stands/`, `night-run-mini/stand-gate/<stand>/` and this skill. Delete nothing. No commits (except the
  SELF-IMPROVE loop's step 4 when the orchestrator allows it).
- The builder never scores itself. The **gate stops the run**: no other views, no seam join, no game files before Luke's OK.
- zsh: separators as `echo '-----'`, never a bare `echo =====`.

## Start of every stand
Read `LESSONS.md` (whole) and the last rows of `METRICS.csv`; apply what fits. `zsh "$S/smoke.zsh"` (~5 s, no Blender).

## 1. LAYOUT (plain python)
```
python3 -I "$S/stand_layout.py" <stand> [--snow]
```
Ports the game's own stand (`HuntLayout.stand`, seeded `hunt/<zone>`; the RNG is proven equal to the Swift): one
viewpoint per spot (= one view), the host trees inside the stand that finds hide behind, the ring of trees, logs, stumps,
props; each view's trees ahead; the zone's species with their sourced hosts (`species.json hosts`); the stand photos
ranked. Writes `layout.json`. Pass every `FLAG` line on (missing ledger rows, < 3 photos, hosts not in the stand).

## 2. KIT (once per ecotype, again after a species.py edit)
```
zsh "$S/run_heavy.zsh" kit-<ecotype> build_kit.py -- <nordic_woods|cascade_lowland|silver_fir_heights> [--snow]
```
`species.py` = the species table (kind spire / pine / broad, bark, crown, foliage hexes, each tell quoted); `trees.py` =
one parametric tree per species. Writes `stands/_kit/<ecotype>/kit.png`: one tree per species in a row. Check each
silhouette against its tell (spruce: drooping lower skirts; hemlock: drooping leader; cedar: spike top, buttress;
pine: bare trunk, orange upper bark, domed crown; birch: white bark, dark base; maple: several trunks).

## 3. LOOK TEST (one view, low samples)
```
zsh "$S/run_heavy.zsh" look-<stand> look_test.py -- <stand> [--view 0] [--snow] [--samples 16] [--pct 50] [--round N] \
    --scale 2 [--tiles 2x2] [--tile-region x0,y0,x1,y1]
```
Builds the stand in the view's frame with the hunt camera (pitch 24, d 5.4, L 4.6). **The look is built on the pano
method** (`pano_look.py`, copied from `Art/forest/f1-pano/crisp_forest_pano.py`, the Spruce and moss scene that looked
good; `stand_scene.build` calls it, the quick kit is left only for snow or `FFS_LOOK=kit`): its widening ground rows with
hummock / cushion / lump relief and trunk mounds, the two-moss shader with needle-duff litter, the lathe trunks with
root flares and twig whorls, crowns as clay lathes with dithered gaps (dappled sun), bilberry / lingonberry / heather /
grass / cone / leaf / needle / twig prototypes instanced in noise patches, the stump and fallen-branch rules for the
game's logs and stumps, its day sun 4.6 + fill 0.35 + world #B9C9C0 and the ground-dense fog box. Kept from the game:
its trees, logs, stumps and props at their places, fill trees darted only > 11 m from the stand middle; from species.py:
the Nordic tells (pine orange upper bark over grey-brown plates, birch white with a dark rugged base). Per-ground
numbers live in `pano_look.LOOK` [p]. Keep each round's scripts in `look/rounds/r<N>_*/` (+ COMMAND.txt), so any round
re-renders exactly. Writes `look/hero.png` (round N: `hero_rN.png`) and
`look/look.json`. `CHECK FAIL image` = black, blown or flat: fix before anyone looks.
**Zoom (Luke: pinch to 2x while hunting; nothing may change).** `--scale 2` renders the SAME built scene again in the
same Blender run at exactly twice the 1x pixels (same seed, light, camera, nothing rebuilt) -> `hero[_rN]_2x.png`;
`--tiles CxR` makes that 2x frame as border tiles instead (`tiles_2x[_rN]/`). It also writes `look/anchors.json` (per
view: each find spot's ground point, normalised 0-1 and in px at 1x and 2x, same camera; `CHECK anchors` must PASS)
and runs `zoom_check.py` -> `look/zoom[_rN]/`: zoom-1x.png (1x crop scaled up), zoom-2x.png, zoom-pair.png, zoom.json
(detail = mean gradient 2x / scaled-up 1x, Laplacian ratio; colour gap in levels, dE). A zoom FAIL is a look FAIL.
Rounds run at `--pct 50` (the 2x is then phone size); the gate hero at `--pct 100 --scale 2` (2x phone density).
Too heavy = `GUARD`, or the 2x render > 8x the 1x seconds [p]: re-run with `--tiles 2x2` (the default fallback: the 1x
view as now + 2x tiles, loaded only for the zoomed area). Log the choice, seconds, MB and peak memory (METRICS + LESSONS).
Before the critic, compare colours with a stand photo: `"$BPY" ~/.claude/skills/blender-render/scripts/compare_to_reference.py
<photo> look/hero.png --regions "$S/regions.json" --out look/colour.png` (photo = pair photo 1 after step 4, or the
first eye-level photo) and move the
species / ground hexes [p] toward it (one edit).

## 4. PAIR
```
"$BPY" "$S/pair.py" <stand> [--hero look/hero_rN.png] [--snow]
```
Picks the 3 stand photos closest in colour (histogram + mean colour; eye-level / floor photos preferred, Luke's win
ties) -> `look/pair.png` (render | 3 photos, labelled) and `pair.json`.

## 5. CRITIC (orchestrator; the builder has no Agent tool)
**realism-critic**, blind: give only the hero (or pair) path, the 3 pair photos as references, one unused stand photo
renamed neutrally as the real-photo control, the subject "a <stand name> forest view, <map name>, phone game
background", target 8, and a crops folder `look/critic/`. Never the scripts, layout, notes or earlier scores. Target 8,
floor 7; a control photo scored < 8 means re-run that critic. Below target: the builder fixes the top 3 tells in one
change group, renders `--round N`, re-pairs; **at most 2 fix rounds**, then Luke decides. Accept a round better than
its input with no tell above severity 2 (blender-render rule). Write each round to `look/critic.json`
(`{"view":0,"rounds":N,"scores":[...]}`) and every tell into LESSONS.md before fixing. Details: `CRITIC.md`.

## 6. GATE: STOP for Luke's OK
```
"$BPY" "$S/pair.py" <stand> --hero <best hero> --gate
```
Writes `night-run-mini/stand-gate/<stand>/`: hero.png, photo_1-3, pair.png, the hero's zoom-1x / zoom-2x /
zoom-pair.png + zoom.json, anchors.json, and GATE.md (what Luke is asked, sources, scores, zoom numbers). `FLAG no
zoom` = run the `--pct 100 --scale 2` look test first. The orchestrator adds one STATUS-mini.md line: `STAND GATE READY <stand>` with the scores. Stop here.

**After the gate (only once Luke says OK; described, not done yet):** every view of the stand (`look_test.py --view N
--scale 2`, `final` samples, full size, the zoom choice above, anchors per view); the 360 panorama per view with `crisp_forest_pano.py`'s PANO passes; the seam-blend join
(PLAN section 2 method: `f1-pano/stitch_pano.py` even out brightness, blend across the 10 deg overlap, then
`seam_metric.py`: every join within 1.3x of its surroundings); the game files (`make_app_pano.py`, `app_small_files.py`,
depth / sun-visibility / ground-height maps as in `Art/forest/pano/pano.json`); night and rain as tints of the day
picture. Gates then: seam numbers pass, screenshots at 0 / +-45 / +-135 deg, side by side >= 8 average, each >= 7.

**Queued after the Nordic stand gate (one heavy job at a time, behind the lock):** the Spruce and moss panorama in today's
test build at 2x, same seed and settings (`crisp_forest_pano.py` run unchanged through `pano_2x.py`; ~4x the 1x 1352 s
day faces, so ~90 min [estimate], `run_in_background`):
`R1=".../Mushroom-Game/night-run/build-2026-10-26/B/pano-r1"` (the 1x render; check it is the build's), `O=<app>/Art/forest/stands/_pano2x/spruce_moss`:
```
PANO=1 PASSES=plate,pano_day zsh "$S/run_heavy.zsh" pano2x pano_2x.py -- "$O" final
"$BPY" "$S/zoom_check.py" --one "$R1/plate_day.png" --two "$O/plate_day.png" --out "$O/zoom-plate"
"$BPY" "$S/zoom_check.py" --one "$R1/pano_faces/day_front.png" --two "$O/pano_faces/day_front.png" --out "$O/zoom-front"
```
Too heavy: `PANO2X_TILES=2` (each face as 2 x 2 tiles; zoom_check `--tiles "$O/pano_faces/day_front_tiles"`). Copy
both zoom sets to `night-run-mini/stand-gate/spruce_moss_pano2x/`; METRICS row `pano2x-spruce_moss`.

## 7. MUSHROOMS IN THE STAND (one close shot)
```
zsh "$S/run_heavy.zsh" close-<stand> place_mushrooms.py -- <stand> [--view 0] [--ids a,b,c]
```
Rebuilds the stand, imports 2-3 USDZ finds from `Art/finds3d/<id>/` (default: the zone's species that have a model),
sizes each to its plan's sourced cap diameter, stands them at the foot of the nearest in-view host trunk (how finds hide
in the game), uses the builder's own still materials, renders `look/close.png`. Score it with the realism critic and log
the score; do not fix the mushrooms here (that is fungi-mushroom-builder's job, with this score as evidence).

## 8. HONE
- `LESSONS.md`: append every critic tell and every Luke correction (word for word, `Luke:`) the same day.
- `METRICS.csv`: `python3 -I "$S/metrics.py" <stand>/view<N> --minutes <m> --tokens-k <k> --fix-rounds <n> --critic-score <s> --result <pass|floor|fail|gate> --look look/look.json --zoom look/zoom/zoom.json` (fills the zoom mode, seconds, MB, peak memory, detail and colour columns).
- End with `../SELF-IMPROVE.md` (retro, promote, prove with `smoke.zsh`, commit only if allowed, prune every 5th run).
  Its golden case for this skill: smoke.zsh + Spruce and moss view 0 (`look_test.py spruce_moss`) beside
  `Art/forest/pano` / Luke's Spruce and moss photos. Gates and Luke's rules are never changed by it.
