---
name: splat-forest
description: "Gaussian splats in RealityKit (iOS 27): render training views in Blender (RENDER.md, mini), train with Brush on the MacBook, check, and load with GaussianSplatComponent, for a per-species mushroom splat that moves with the real mushroom (V7) or a specimen-inspection splat (V6). Forest splats are paused (V14: baked won). Use for Brush, .ply splats, 'mushroom splat', 'train the splat', SH degree, splat haze. Not for baked places (blender-to-phone, realitykit-world)."
---

# splat-forest

Version 0.2, 6 Nov 2026 (W27 skill review). 0.1 W2 (MacBook: Brush, EngineLab wiring); render half W1 (mini, `RENDER.md`, merged in from ls/v5-engine-art); 0.2 records V14 (forest splats paused), folds the W2-W6 lessons into the recipe.

## Status
- V14 (Luke after playing): "go with baked and then the mushroom being splat"; the splat forest "was quite abstract and didn't actually have a true feel to it". The forest stays baked (V44: the whole app is baked). Forest-splat steps below are history; reuse them only for an object splat.
- V14 also: the bracket splat "looks more real" but is "incomplete": "make the splat complete". V7: "Each species gets its own small splat" that moves with the mushroom; V6: a specimen-inspection splat later. Not built into FungiV5 yet; the demo uses meshes (V19: "Bracket is the mesh for the beta, splat later").

## Rules (quoted from DECISIONS-V5)
- C1: "a real-time 3D world drawn on the phone, not pictures with things on top". So the pick log, the ground under it and the mushroom stay real meshes; the splat is everything else (splat.v1: mushrooms and pick log hidden in the training views).
- C2: three viewpoints, "a free look, fully go around, and zoom in", bounded patch: the training views follow the paths between the 3 viewpoints plus close orbits of the pick log.
- V3 disk: `tools/board.zsh disk` before training; no training under 30 GB free.

## Install (done on the MacBook, 4 Nov)
- Brush v0.3.0 release binary (Apache-2.0), sha256 checked against the release's .sha256:
  `gh release download v0.3.0 -R ArthurBrussee/brush -p 'brush-app-aarch64-apple-darwin.tar.xz*'` into `~/tools/brush-0.3.0/`, `tar xf`, `xattr -d com.apple.quarantine`.
- Binary: `~/tools/brush-0.3.0/brush-app-aarch64-apple-darwin/brush_app` (`-V` says `brush-cli 0.3.0`). No Rust needed.

## Train
1. Verify the delivery mail's sha256 list for every file (`shasum -a 256 -c`). Use nothing that does not match.
2. Under the heavy-job lock:
   `FGC_WAIT=120 zsh <newest branch>/.claude/skills/fungi-game-check/scripts/lock.zsh run splat-train zsh scripts/train_splat.zsh <Art/engine/<forest>> [steps]`
   It runs check_splat.py on the views, trains (SH degree 0, at most 2.5 M splats [p]), writes `<forest>_forest.ply` and `splat.json` (count, bytes, seconds, steps, tool, version), re-runs the check and prints the sha256.
   Train from a folder holding only `images/` and `transforms.json` (Brush picks the json itself and treats a lone .ply as the start cloud); every image over 16 KB (Brush's "early eof" = a small or truncated image).
3. Log the time and count on the board. Before it goes to a phone: count splats above opacity 0.1 and score a few views against their training pictures (a rough blob preview with Blender's Python + numpy tells sharp from fog). Lowering the growth threshold alone adds faint splats, not sharpness.

## Load (RealityKit, iOS 27)
- API (checked in the iOS 27.2 SDK swiftinterface and Apple's GaussianSplatComponent page): `LowLevelBuffer` -> `GaussianSplatResource.BufferDescriptor` (buffer, format, stride, offset) per property -> `GaussianSplatResource.BufferResource(count:position:scale:rotation:opacity:sphericalHarmonics:(desc, degree))` -> `GaussianSplatResource` -> `GaussianSplatComponent` on an Entity.
- Layout used: interleaved 15 floats: position 3, scale 3, rotation 4 (r, x, y, z = PLY rot_0..3), opacity 1, SH DC 3, pad 1.
- Brush PLY is raw: log scale and logit opacity, so set `scaleActivation = .exponential`, `opacityActivation = .sigmoid` (Apple's default is identity). Brush field order is f_dc, opacity, rot, scale, x y z: read by name, never by position.
- The framework does not read files; EngineLab's `SplatData.ply` parses binary little-endian float PLY.
- Splats are device only: the iOS 27.2 **Simulator SDK has no GaussianSplatComponent at all**, so wrap the build in `#if !targetEnvironment(simulator)` and test on a phone (Apple7 GPU or newer).

## Object splat (load) (W4 step 3, mini, 5 Nov)
- **Train from the very mesh the game draws**, rendered in that mesh's own frame (the attach is then identity, scale 1), with a **transparent background** (`--rgba`): grey backgrounds grew a haze shell 0.3-1 m round the bracket. Include views from below, the host side and close on the join so the underside and attachment are complete (V14). Crop to the bounding radius + margin before it ships (`Art/engine/northern_red_belt/tools/crop_splat.py`). Brush writes f_rest_* alphabetically (f_rest_10 before f_rest_2): build field names, never trust header order. SH 3 = 59 floats a splat vs 14 at SH 0.
- One small splat per species that moves rigidly with the real mushroom (V7): EngineLab loads `Engine/<species>/<species>_splat.ply` (or the same name in Documents) with the same `SplatData.ply` reader and adds it as a **child of the bracket entity**, so the glide-in and the placeholder pick (lift-off, scale 0.9) carry it with no extra code.
- Frame: the object set is rendered from W1's in-scene bracket USDZ in its own stage frame (metres, y up, x east, z south, every prim identity), which is the bracket entity's local frame as the app loads it, so the attach is **identity, scale 1** (`MushroomSplat.attach`, unit-tested with the lift-off). transforms.json is OpenGL/Brush like the Alder set: no axis swap.
- The switch "mushroom: mesh / splat" hides the mesh by removing its ModelComponents (kept in a list, restored on mesh) so the collision shapes and the tap pick still work; isEnabled = false would also turn the pick off. Without the file it says "mushroom splat not yet delivered" and stays on mesh.
- What RealityKit can show (iOS 27.1 SDK, RealityFoundation swiftinterface): `public enum SphericalHarmonicDegree : Swift::UInt8 { case zero case first case second case third }`, passed as `sphericalHarmonics: (BufferDescriptor, SphericalHarmonicDegree)`: so view-dependent colour up to SH degree 3 is in the API. Since W6 (5 Nov, mini) `SplatData.ply` reads `f_rest_*` too (degree 1-3 from the field count 9/24/45) and passes that degree: per splat 12 + 3(d+1)^2 floats, SH block at float 11, coefficient-major with RGB together (c0 = DC, c1.rgb, ...), regrouped from the PLY's channel-major f_rest. The layout was found by testing; Apple does not document it, so check on a phone (wrong layout = colour that swims as you look round). The stats line says "SH n" for the forest and the mushroom splat.

## Check
- `python3 handoff/v5/board/contracts/check_splat.py Art/engine/<forest>/splat_views` prints PASS (with splat.json beside the folder it also checks count 0.5-3 M and the file).
- EngineLab unit tests `plyReaderFindsFieldsByName`, `plyReaderRejectsAscii` pass; device build succeeds (`-destination 'generic/platform=iOS' CODE_SIGNING_ALLOWED=NO`).

## Lessons (newest last; W2-W6 folded above on 6 Nov, W27)
- 2026-11-04: Brush speed on the MacBook: 60 views x 256 px, 3000 steps = 17 s; the v1 Alder forest (30k steps, 768 k splats, 43 MB) took 2561 s.
- 2026-11-05 (W4): the W1 bracket mesh is not a uniform scale of the species model (Procrustes 0.973, up to 1.3 cm left over): a splat trained on the model never sits on the game mesh; check by vertex fit before any side-by-side.
- 2026-11-05 (W6): the RGBA rule works: a 459-view transparent set gave a red belt splat with every splat within 10.3 cm of centre, no crop needed, 17,561 of 27,231 above opacity 0.1.
