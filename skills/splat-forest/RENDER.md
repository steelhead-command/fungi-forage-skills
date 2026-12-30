Render half of splat-forest (merged onto ls/v5-demo in the W27 review; forest splats paused by V14, so use it for object or specimen splats).

# splat-forest (render half: Blender training views on the mini)

Version 0.1, 5 Nov 2026 (V5 card W1, mini). Written from the first real run: Alder creek, 425 views rendered, 370 kept,
Mac mini M4 16 GB, Blender 5.2. Sources: `Art/engine/alder_creek/STEP1.md`, `STEP2.md`; scripts in
`Art/engine/alder_creek/tools/`. The train + load half (Brush on the MacBook, RealityKit) is splat-forest/SKILL.md.

## Rules (quoted from DECISIONS-V5)
- V1 Engine comparison first (Luke, 4 Nov evening): ""2 looks, RealityKit": Alder creek as (A) a Gaussian splat forest with real baked meshes for the pick log, ground and mushroom, and (B) a classic baked-mesh scene, both in RealityKit; judged by "You on the phone + numbers": Luke plays both, beside measured frame rate, load, memory, size and a blind critic. The mini stops the V4 360 rollout after Birch slope."
- C1 Basis: "a real-time 3D world drawn on the phone, not pictures with things on top. The mushrooms must not be "just stickers put onto a nice rendered log" (D26 R1); free camera moves "going inside a 3D space, going for a mushroom and picking it up" like AAA games (D26 R3). Engine: Apple RealityKit by default, Unity as the fallback (D28 E1 default, reversible; Unreal not the fix on iPhone, research 4 Nov)."
  So the mushrooms AND the pick log are hidden in every training view; they stay real meshes (blender-to-phone).
- C2 Forest shape: "three viewpoints per forest, "a free look, fully go around, and zoom in" (D25 Q1), in a bounded patch around them, not an open world (D28 E4)."
  So views follow the paths between the 3 viewpoints at eye height, plus close orbits of the pick log.
- splat.v1: 300-500 views, about 1600 px, transforms.json (OpenGL camera-to-world) + views.json.
- Disk rule: training views go in the card's art folder outside git and travel by `rsync` with a sha256 list, not git.
  Only the two jsons and SHA256SUMS are copied into git (`Art/engine/<forest>/splat_views/`).

## Scripts (Art/engine/alder_creek/tools/)
- `splat_cameras.py` -> `cameras.json` (the camera plan). Run `python3 -I tools/splat_cameras.py`.
- `run_views.zsh <out> [args]` -> `render_splat_views.py` under the one-heavy-job lock (FGC_WAIT=120) and freeze guard.
- `write_splat_json.py <splat_views dir>` -> transforms.json + views.json, with the drop rule.
- Check: `python3 handoff/v5/board/contracts/check_splat.py exports/<forest>/splat_views`.

## Recipe
1. **Export the world** first (blender-to-phone step 1). Alder creek world.blend 83.8 MB, in viewpoint 0's frame.
2. **Camera plan** (`splat_cameras.py`). Patch centre = middle of the 3 viewpoints (Alder creek x -2.218, z -0.148),
   radius 25 m [p]. 1600 x 1200, 70 deg horizontal field of view. Alder creek, 425 views:
   - 200 path: loop 0-1-2-0 (8.3 / 7.3 / 6.8 m), a station every ~0.4 m, 4 looks each (ahead / side / back / diagonal,
     pitch -30 to +20), +-0.35 m sideways and +-0.12 m up/down sway, eye height linear from viewpoint y along each leg.
   - 108 look rings: 36 per viewpoint (16 at -10 deg, 12 up at +25 deg, 8 down at -35 deg), 0.25 m round the eye.
   - 117 orbits round the pick log (hidden): 3 distances off its surface (0.20 / 0.35 / 0.50 m) x 5 along it x 7 angles
     over the top, plus 12 end views.
   - Keep 0.3 m off layout trunks; fill trees are not in the layout, so the render ray-casts clearance per view
     (6-ray probe, stored as `nearest_m`).
3. **Hide** the mushrooms and the pick log (Alder creek: no mushroom objects in the world; log:805 hidden). views.json
   records it (check_splat requires it).
4. **Fog box off.** The EEVEE-era whole-scene fog volume cost ~85 % of Cycles time (351 s vs 54 s a view at 32 spp) for
   a near-identical look, and the mode B bake cannot carry a volume, so both modes go without it; haze is added on the
   phone equally to both. `--nofog`; views.json `fog_box: false` + `fog_box_reason`. Reversible.
5. **Measure 5 views first** (`--ids ... --names test`), log s/view, write the ETA (views x s/view) before the full run.
6. **Render**: Cycles, Metal GPU only (no CPU device), 32 spp, adaptive 0.02, OIDN, 16 transparent bounces, the source
   light as exported, no per-view trims. Resumable:
   `W1_LOGDIR=<out>/_logs zsh tools/run_views.zsh <out>/images --samples 32 --tb 16 --nofog --skip-existing --times <out>/_logs/render_times.json`
   (`--skip-existing` skips a PNG on disk over 16 KB; PNGs are written to a temp name then renamed).
7. **Frame transform** (in `write_splat_json.py`): the render uses `matrix_blender` (viewpoint 0's frame); transforms.json
   uses `transform_matrix` in a game-aligned Blender world (x east, y north, z up) converted with (x, y, z) -> (x, z, -y):
   x east, y up, z south, OpenGL camera (looks down -z, y up). Game frame = (x, y, -z). The baked meshes use the same frame.
8. **Drop near / dark views** (`write_splat_json.py`): nearest surface under 0.25 m or mean sRGB luminance under 0.10
   (`_logs/brightness.json`). Alder creek: 55 dropped (28 path, 27 orbit, 0 ring), 370 kept; PNGs stay on disk and
   views.json lists each with its reason (`dropped`).
   `python3 -I tools/write_splat_json.py <out>`
9. **SHA256SUMS** beside images/, regenerated after any drop; rsync the folder to the MacBook (not git); mail the list. Command (inside splat_views/): `find . -type f ! -name SHA256SUMS | sed "s|^\./||" | sort | xargs shasum -a 256 > SHA256SUMS` (every file, relative paths, as W1 shipped it).
10. **Check**: check_splat PASS.

## Measured (Alder creek, 4-5 Nov)
- One run, 0 failed views, 0 re-runs: wall 19,327 s (5.37 h) incl. load; render 5.28 h.
- Mean **44.8 s a view** (ring 45.2, path 45.3, orbit 43.4; range 17-54 s). Peak memory 5.2 GB.
- ~3 MB a PNG: images/ 1.3 GB for 425 views. Load: file open 0.3 s.
- For comparison: fog on 32 spp 348-440 s a view (~44 h for the set); 128 spp fog on ~1,000 s (~117 h).

## Check
- `check_splat.py exports/<forest>/splat_views` prints PASS (300+ images, one size, every frame present, 4x4 matrices
  with last row 0 0 0 1, views.json says mushrooms and pick log hidden).
- views.json has seconds per view, paths and orbit centres, fog_box, and the dropped list with reasons.
- SHA256SUMS matches the images (`shasum -a 256 -c`) on both Macs.
- A few test views look right (committed as q90 JPEGs, 0.5-0.8 MB; not PNGs in git).

## Lessons (newest last)
- 2026-11-04: enabling the CPU as a second Cycles device (Embree) beside the Metal GPU made views crawl; GPU-only fixed it.
- 2026-11-04: the EEVEE-era fog box (a whole-scene volume in Cycles) cost ~85 % of render time (351 s vs 54 s a view) for a near-identical picture; turn it off and decide it once for both modes.
- 2026-11-04: measure 5 views (path, ring, orbit) before the full set and write the ETA: it turned a 44 h plan into 6.4 h (measured run 5.37 h).
- 2026-11-05: 55 eye-height views had a surface within 0.6 m (low crowns, saplings); views with a surface under 0.25 m (e.g. 0231 inside a crown, 0.02 m) or mean luminance under 0.10 (0385, 0.037) were dropped from transforms.json, not re-rendered. Probe clearance at render time so the drop needs no re-render.
- 2026-11-05: lime-green blocks in a view were crossed leaf cards in sun seen from below (ray-cast hit names), the same world as the approved 360s; ray-cast the pixel before re-rendering.
