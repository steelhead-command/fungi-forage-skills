---
name: forest-ambience
description: "Make or change the game's habitat ambience loops (wind, birds, creek) silently: synthesize seamless loops, set loudness offline to -30 LUFS, encode gapless AAC .caf, check the seam numerically, source every bird species. Use when adding a habitat sound, changing an ambience, or anyone asks for forest sound, birdsong, wind or water in the game. Not for pick sounds (pick-feel) or music (V30: no music)."
---

# forest-ambience

Version 0.3, 6 Nov 2026 (W51). 0.1 W21 (MacBook); 0.2 folds W21-W23 lessons into the recipe; 0.3 adds Nordmarka's six loops (W51). Code: branch ls/v5-demo, `Audio/Ambience/` (one loop per Oregon habitat: old_growth, young_growth, plantation, alder_creek, burn; one per Nordmarka habitat: nordmarka_<habitat> + README), `Audio/Ambience/tools/` (make_ambience.py, make_nordmarka.py, build.zsh `<scratch> [oregon|nordmarka]`, check_seam.py, apply_gain.py); the app side is FungiV5 `Ambience.swift` (`loopName(habitat:map:)`).

## Rules (quoted)
- V30: "ambience only, no music".
- Sound is checked offline, never aloud (CLAUDE.md: "Check sound offline (render and measure), never out loud"). No afplay, no Simulator audio.
- Sources: CC0 downloads (licence + URL beside each file, own empty folder, untrusted) or self-synthesized. Bird species must live in the map's forest, with a source quote and URL: western Oregon Cascade forest for Oregon; Norwegian forest in Sør-Norge for Nordmarka (Store norske leksikon snl.no gives Norwegian range, habitat and a voice line; English Wikipedia fills the call detail). If unsure, no birdsong. No Pacific Northwest bird on the Norway map (V52).

## Recipe
1. Edit a habitat function in make_ambience.py (layers: `wind`, `creek`, `scatter` events, `circ_reverb`; levels in `mix`).
2. `zsh Audio/Ambience/tools/build.zsh <scratch>`: synth -> ebur128 -> gain to -30 LUFS -> `afconvert -f caff -d aac -b 128000` -> decode -> seam + loudness report.
3. Pass: every loop PASS on the seam, I within -30 +-0.5 LUFS. Look at a spectrogram sheet (ffmpeg showspectrumpic; this ffmpeg has no drawtext, so label order in text).
   Check loudness range too (LRA about 13 LU like the others; a gusty wind at depth 0.8 gave 21 LU, 0.5 fixed it), not only integrated loudness.
4. Update the README table with the new numbers.
5. In the app: `AVAudioPlayer` at the file's own level (`numberOfLoops = -1`, `volume = 1`), session category `.ambient`, one loop per stand's habitat. Under tests or `-silent` (KitMode.silent) never make the player, and test `hasPlayer == false`, so nothing can sound on the Mac.
Scripts: run our own with `python3 -P` (`-I` hides the user-site numpy; keep `-I` for scripts that read downloads). afconvert writes float WAV as WAVE_FORMAT_EXTENSIBLE (0xFFFE): parse by bits per sample.

## Checklist
- Loop built in the periodic domain (irfft noise, whole-cycle LFOs, wrap-around events, circular reverb) so the seam is seamless by construction.
- Decoded length = exact frames (afinfo shows priming/remainder trimmed).
- Bird-band (1.2-5.5 kHz) peak 9-20 dB over its median: audible but background.

## Lessons (newest last; W21-W23 folded above on 6 Nov, W27)
- 2026-11-06 (W23): still unheard by anyone: whether AVAudioPlayer honours the .caf's priming trim (gapless join) stays open until Luke listens on the phone. Ask him in the next play page.
- 2026-11-06 (W49): every stand now plays its habitat's loop (one name table in Ambience.loopName; Nordmarka's habitats borrow the nearest Oregon loop [p]). The W21 birds are Pacific Northwest species, so a Nordmarka set of loops with sourced Norwegian birds is the next ambience card.
- 2026-11-06 (W51): `python3 -P` also drops the script's own folder from sys.path, so a second generator cannot simply `import make_ambience`. Done in make_nordmarka.py: `sys.path.insert(0, <script dir>)` at the top. Rule: a tool that reuses another of our tools inserts its own folder.
- 2026-11-06 (W51): the seam loudness check failed once (3.27 dB vs 2.84) because a bird event straddled the join; the loop was still seamless (circular build). Fix: another seed. Rule: never loosen check_seam; change the seed or the event count.
- 2026-11-06 (W51): boreal conifer birds (goldcrest, crested tit, treecreeper) sing above 5.5 kHz, where the 1.2-5.5 kHz band check does not look. Also measure 5.5-9 kHz peak over median; pine ridge read 32 dB over a near-silent high band, so raise the needle hiss (band to 9 kHz) rather than cut the birds. Both maps have a `new_growth` habitat: the loop name needs the map, not only the habitat.
