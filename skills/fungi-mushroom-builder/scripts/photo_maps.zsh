#!/bin/zsh
# photo_maps: one licensed or own photo patch -> texture maps via local-materials (free, offline), and a SOURCES.md line.
#   zsh photo_maps.zsh <species> <square patch.jpg> <licence: own|CC0|Unsplash|Pexels|public domain|CC BY> "<what it shows>" \
#       [preset leather] [equalize 0.8] ["<attribution: author, page URL, source photo + crop>"]
# CC BY: allowed for surface maps only when Luke asked for it (29 Oct 2026, button mushroom) and the attribution is given.
# CC BY-SA stays look-only (share-alike would bind the game's textures); non-commercial / no-derivatives never (PLAN.md 6a).
# Runs under the one-heavy-job lock (material-lab runs a learned depth model).
HERE=${0:A:h}; APP=${HERE:h:h:h:h}
LOCKSH=$APP/.claude/skills/fungi-game-check/scripts/lock.zsh
sp=$1; photo=$2; lic=$3; shows=$4; preset=${5:-leather}; eq=${6:-0.8}; attrib=$7
case ${lic:l} in
  own|luke|cc0|unsplash|pexels|"public domain") ;;
  "cc by"|cc-by|"cc by 4.0") [[ -n $attrib ]] || { echo "STOP CC BY needs the attribution (author, page URL) as argument 7"; exit 2; } ;;
  *) echo "STOP licence '$lic' cannot be used as a texture"; exit 2;;
esac
[[ -x ~/.local/bin/material-lab ]] || { echo "STOP material-lab is not installed (~/.local/bin/material-lab): keep the procedural recipe, leave texture.maps_dir unset"; exit 3; }
out=$APP/Art/finds3d/$sp/maps
mkdir -p $out
zsh $LOCKSH run fmb-maps-$sp zsh $HERE/freeze_guard.zsh ~/.claude/skills/local-materials/scripts/make_maps.sh "$photo" "$out" "$preset" "$eq" || exit $?
echo "- $(date +%F) ${photo:t} | licence $lic${attrib:+ | attribution: $attrib} | shows: $shows | preset $preset, equalize $eq | used for surface detail only (colour_mode detail: light/dark, relief and roughness; hue from the profile hexes)" >> $APP/Art/finds3d/$sp/SOURCES.md
d=$out/${${photo:t}%.*}-blender
echo "maps: $d  (set plan.json texture.source=photo and texture.parts.<part>.maps_dir=$d, patch_cm=<real width of the patch in cm>)"
