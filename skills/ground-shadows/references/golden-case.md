# Golden case (ground-shadows)

The case every change to this skill is run against. Written by W1064, Sat 19 Dec 2026. Pictures only: nothing here was ever saved into a game picture.

## The case

- Forest: new growth, `oregon_D1S2_patch.usdz` as on `ls/newgrowth-wood` ba7dda014, 170,866,331 bytes, sha256 `6aeb44137d830ce6cca4779b56714a8a419913884dd2b4f151409a43a820a9ea`. Always a frozen copy in the job's own folder.
- Wood: the leaning log, piece 250 of the `logs` mesh (4.3 m from place 2). It is not raised: every slice is sunk 3 to 17 cm.
- Its neighbours, run with it: the three stumps (pieces 289-291 at place 1, 271-273 at place 2, 274-276 at place 3) and the thin trunk in front of the place-1 stump view (`bark_PSME:2153`).

## Settings that gave these numbers [p]

- Mask: wood counts in full within 5 cm of a floor dot, fades to nothing at 15 cm; 96 rays a dot; 5 mm columns.
- Light factor = (1 - blocked share) to the power 1.3 (soft), 2.5 (medium), 4.0 (strong); never asked below 0.45; fixed dither.
- Measure: from the meeting line. Crease = first 6 cm. Wide strip = 2 to 20 cm. Both against the floor 50 to 100 cm out. Drawn value = colour x light^2.2.

## Expected numbers

Crease / wide strip from the meeting line. In brackets: the old measure (outline seen from above).

| Wood | Today | Soft | Medium | Strong |
|---|---|---|---|---|
| Leaning log 250 | 1.16 / 1.27 (1.21 / 1.29) | 0.70 / 1.15 (0.89 / 1.22) | **0.59 / 1.09** (0.74 / 1.17) | 0.55 / 1.05 (0.66 / 1.13) |
| Stump 289-291, place 1 | 1.04 / 1.07 (1.00 / 0.94) | 0.86 / 1.04 | 0.76 / 1.02 | 0.69 / 1.00 |
| Stump 271-273, place 2 | 0.95 / 0.96 (0.97 / 0.94) | 0.81 / 0.94 | 0.73 / 0.92 | 0.66 / 0.90 |
| Stump 274-276, place 3 | 1.38 / 1.40 (1.13 / 1.13) | 1.17 / 1.36 | 1.04 / 1.33 | 0.94 / 1.30 |
| Thin trunk `bark_PSME:2153` | 1.00 / 0.99 | 0.68 / 0.94 | 0.57 / 0.90 | 0.51 / 0.87 |

- The old measure does not move for the stumps at any strength (1.00 / 0.94, 0.97 / 0.94, 1.13 / 1.13): it looks at a strip the shade never reaches. That is why the front desk ruled that the meeting line counts.
- Luke's video reads about 0.55 in the crease and 0.9 to 1.1 on the wide strip. Mark [p]: crease 0.70 or less at medium, wide strip 0.95 to 1.10. The log is green at medium. Stumps 1 and 2 are just over at medium (0.76, 0.73) and under at strong. Stump 3 is **moss glow**: it stands in a bright moss patch that shade cannot reach.
- Blocked share beside the log, by distance from the meeting line in 2 cm steps: 0.57, 0.37, 0.23, 0.13, 0.06, 0.01, 0. Beside the stumps in the first 2 cm: 0.23 to 0.28. Beside the trunk: 0.45.
- Mask size: 137,517 floor dots of `ground_core_lm.jpg` (of 16.8 million), 4,823 dots of `cards_lm.png` on 598 leaf cards; 44 card dots shared with another card left alone. All of the shade falls inside the inner floor picture: no seam is crossed.
- Checks at every strength: dots changed outside the mask 0; dots brighter 0; black dots 0 before and after; biggest step between seen shaded dots 17 today, 17 / 16 / 16 after. Two runs of the numbers step give the same file byte for byte.
- A few of the very darkest dots land at about 0.40 instead of 0.45, because a stored dot is a whole number.
- Screen share that changes at medium: 2.2 % of the log view's dots, 0.7 % of the stump view's dots; none brighter.
- Blind critic (five unlabelled today / medium pairs): shaded picture picked on both log pairs; the unshaded side picked, unsure, at the stump foot and the two trunk-foot pairs; no stain, band or ring named.

## Run it again

`S` = the job's scratch folder, `SK` = this skill's `scripts`. One at a time; read `df -h /` and `sysctl vm.swapusage` first.

1. Freeze the forest folder into `S/frozen/`, check the sha256.
2. `python3 SK/forest_dump.py S/frozen/oregon_D1S2 S/dump`
3. `OMP_NUM_THREADS=1 nice -n 15 python3 SK/contact_number.py S/dump --json S/before.json --md S/before.md` (expect piece 250: contact 1.29, crease 1.21, from the meeting line 1.27 / 1.16)
4. `OMP_NUM_THREADS=1 nice -n 15 python3 SK/shade_mask.py S/dump S/mask --wood 250 289-291 271-273 274-276 --trunk bark_PSME:2153` (7 s)
5. `python3 SK/shade_apply.py numbers S/dump S/mask --json S/numbers.json` (9 s; expect the table above)
6. Stills: Blender with `SK/shade_stills.py` (the command is at the top of that script); the job list used is `B/sheets/W1064/proof/jobs.json`. 32 stills in 3 min 16 s.
7. `SK/shade_parity.zsh pictures <frozen forest file> <sha256> <stills>/proof.json S/numbers.json <stills> S/mask <sheet folder>` (expect PARITY PASS)
8. `B/sheets/W1064/proof/make-sheet.zsh` shows how the sheet was put together.

The proofs of this run are kept in `B/sheets/W1064/proof/`.

## Saved (after Luke's yes to medium, V347)

- `python3 SK/shade_apply.py apply <forest file> S/mask medium S/save/medium` (10 s): SAVE PASS. Floor picture: 134,204 dots asked, 657 blocks re-made in 56 patches, 0 dots moved beyond one ring, stored numbers the same outside the patch box, 5,390 dots moved outside the shade (1 to 3 levels), 4,417 brighter (1 to 3 levels), saved against asked 1.2 levels on average and 6 at most. Cards picture: 3,846 dots, no loss, colour notes kept.
- Repack (W1059 recipe): medium 171,124,855 bytes, sha256 314b020085cb...; "off" is the input byte for byte (6aeb44137d83...); floor only 170,819,981 bytes, sha256 838e87f503ce....
- `SK/shade_parity.zsh file <input> <medium> same_usd.py ground_core_lm.jpg cards_lm.png`: PARITY PASS, 31 of 31 meshes the same.
- `SK/shade_parity.zsh stills <stills from the saved file> <the in-memory stills> medium`: PARITY PASS; 2.2 to 2.5 levels on average, at most 17, over 8 levels on at most 0.08 % of a still.
- Measured again on the saved file: log 0.59 / 1.09, stumps 0.76 / 1.02, 0.73 / 0.92, 1.04 / 1.33: the same as in memory.

