#!/bin/zsh
# place_checks.zsh <W> <F: folder of the floor files> <I: input folder of place> <P: the built place> <B: folder of the built frame_cost> <L: looks.json> <S: scratch> [id D1S1] [1|2|all]
# Every Mac check of a laying, each planted fault first (a planted run HAS to say RED). Part 1: change of shape (14), dots in one place (15), off means off (1). Part 2: hidden (13), foot (18), 5, 8, skips, place_test.
# frame_cost reads PLAN (floor_plan.py --out) and POINTS (scratch only; holds spots, never keep or show it): set both before you start. S must not lie under Desktop.
# ADAPTED from a scratch script of card W1269 (29 Dec 2026): folders are arguments now. NEVER RUN in this form. Try it first on old growth as version 12 has it: every plain run GREEN.
set -u
W=${1:?W}; F=${2:?floor files}; I=${3:?place input}; P=${4:?place}; B=${5:?frame_cost folder}; L=${6:?looks.json}; S=${7:?scratch}; id=${8:-D1S1}; part=${9:-all}
: ${PLAN:?set PLAN} ${POINTS:?set POINTS}; T="$W/tools/floor_pieces"; fc="$B/frame_cost"; PL="$W/FungiForage/Resources/Foray/oregon_${id}_places.json"; O="$S/checks"; mkdir -p "$O/place" "$O/tmp"; N=(nice -n 15)
D="$S/stands/oregon_$id"; [[ -d $D ]] || { mkdir -p "$S/stands"; cp -Rc "$W/FungiForage/Stands/oregon_$id" "$S/stands/" }
export LOGS=${LOGS:-1} FLOOR="$F" PLAN POINTS; X=nofinds+floor+noshoots+nolumps; V=v0,v0p-0.6,v0z80,g2.5
if [[ $part != 2 ]]; then
  print "== 14"; $N python3 -B "$T/pictures_test.py" 14 "$B" "$D" "$F" "$P" "$I" "$O/tmp" | cut -c1-200
  print "== 15, planted"; PLANT=plates $N $fc ties "$D" nofinds+floor g2.5 2>&1 | grep "FLOOR\|has to\|GREEN\|RED"
  print "== 15"; $N $fc ties "$D" $X v0,v0p-0.6,v0z80,v0t90p-0.4,g2.5,g2.5t90 2>&1 | grep "FLOOR\|all\|GREEN\|RED" | cut -c1-300
  print "== 1, planted"; PLANT=one KEEP=0 $N $fc still "$D" nofinds,nofinds+floor0 $V "$O" 2>&1 | grep "against\|has to be\|would"
  print "== 1"; KEEP=0 $N $fc still "$D" nofinds,nofinds+floor0 $V "$O" 2>&1 | grep "against\|would"
fi
if [[ $part != 1 ]]; then
  for k in 0 1 2; do print "== 13, planted in shape $k"; PLANT=$k $N $fc hiding "$D" "$PL" 1 2>&1 | grep "GREEN\|RED" | cut -c1-200; done
  print "== 13"; $N $fc hiding "$D" "$PL" 1 2>&1 | grep "13\|leaves\|GREEN\|RED" | cut -c1-200
  print "== 18, planted"; PLANT=clump $N $fc foot "$D" "$PL" | tail -2; print "== 18"; $N $fc foot "$D" "$PL" | tail -2
  for n in 5 8; do print "== $n"; $N python3 -B "$T/pictures_test.py" $n "$B" "$D" "$F" "$P" "$I" "$O/tmp" 2>&1 | grep "^ok\|^RED\|GREEN" | cut -c1-200; done
  print "== skips, planted"; PLANT=unmarked $N $fc skips "$D" floor 2>&1 | grep "^RED\|GREEN" | cut -c1-200; print "== skips"; $N $fc skips "$D" floor 2>&1 | grep "^RED\|GREEN" | cut -c1-250
  print "== place_test"; $N python3 -I "$T/place_test.py" "$P" "$I" "$L" "$O/place" 2>&1 | grep -v "^ok" | tail -12 | cut -c1-250
fi
print "Delete $O and the file in POINTS now: they can say where a mushroom may stand."
