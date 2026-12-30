# Calling the realism critic on a stand

After `look_test.py` passes its image check and `pair.py` has written the pair, call the `realism-critic` agent (Opus,
it runs at its own effort) once per round. Give it only:
- the image paths: `look/hero.png` (or `hero_rN.png`) and `look/pair.png`;
- the 3 pair photos as reference photos (from `look/pair.json`);
- one more stand photo NOT in the pair, copied to the crops folder under a neutral name (e.g. `img_c.jpg`) and listed
  among the images to score: the real-photo control (realism-critic.md "Calibration"). Keep the key outside that folder;
- the subject: "a <stand name> forest view (<map name>), a phone game's hunt background, seen from standing height";
- target 8, floor 7, and the crops folder `look/critic/`.
Never pass layout.json, the scripts, LESSONS.md, earlier scores or what changed: it is blind on purpose.

Reading the result: overall >= 8 passes; 7 is the floor (flag to Luke at the gate); below 7 -> the builder fixes the top
3 tells, largest cost first, in ONE change group, renders the same view as `--round N`, re-pairs, and the critic scores
it again. At most 2 fix rounds, then stop at the gate with the scores. If the control photo scores < 8, that critic is
miscalibrated: re-run it once and say so. "Looks wrong for the tree - check with a source" tells go to LESSONS.md as
questions, never into species.py without a quoted source. The close shot with mushrooms (step 7) is scored the same way
(subject "mushrooms at the foot of a <host> in a <stand name> forest, close shot"), logged, and not fixed here.
