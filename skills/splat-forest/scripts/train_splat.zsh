#!/bin/zsh
# Train the mode A splat from the mini's splat.v1 training set with Brush, write splat.json, check it.
#   zsh train_splat.zsh <Art/engine/<forest> dir> [steps]
# Needs: Brush 0.3.0 at $BRUSH (default ~/tools/brush-0.3.0/brush-app-aarch64-apple-darwin/brush_app),
#        the board's contracts/check_splat.py at $CHECK. Run under app/.claude/skills/fungi-game-check/scripts/lock.zsh.
set -eu
DIR=${1:A}; STEPS=${2:-30000}
FOREST=${DIR:t}
BRUSH=${BRUSH:-$HOME/tools/brush-0.3.0/brush-app-aarch64-apple-darwin/brush_app}
CHECK=${CHECK:-$HOME/YOUR-FOLDER/Mushroom-Game/handoff/v5/board/contracts/check_splat.py}
VIEWS=$DIR/splat_views
python3 "$CHECK" "$VIEWS"                                  # training set rules first (300+ views, matrices, hidden flags)
# Brush 0.3.0 picks the json itself: exactly one json, else transforms.json; views.json would be a second json, so train from a copy-free view.
TMP=$(mktemp -d); ln -s "$VIEWS/images" "$TMP/images"; ln -s "$VIEWS/transforms.json" "$TMP/transforms.json"
OUT=$DIR/brush_out; mkdir -p "$OUT"
T0=$(date +%s)
"$BRUSH" "$TMP" --total-steps $STEPS --export-every $STEPS --export-path "$OUT" --export-name "${FOREST}_forest.ply" \
  --sh-degree 0 --max-splats 2500000 2>&1 | tail -20        # [p] SH 0: EngineLab reads degree-zero colour only; 2.5 M cap inside splat.v1's 0.5-3 M
SECS=$(( $(date +%s) - T0 ))
PLY=$OUT/${FOREST}_forest.ply
mv "$PLY" "$DIR/${FOREST}_forest.ply"; rmdir "$OUT" 2>/dev/null || true; rm -rf "$TMP"
COUNT=$(head -c 2000 "$DIR/${FOREST}_forest.ply" | LC_ALL=C strings | LC_ALL=C sed -n 's/^element vertex //p')
SIZE=$(stat -f %z "$DIR/${FOREST}_forest.ply")
cat > "$DIR/splat.json" <<J
{"contract": "splat.v1", "forest": "$FOREST", "file": "${FOREST}_forest.ply", "count": $COUNT, "bytes": $SIZE,
 "train_seconds": $SECS, "steps": $STEPS, "sh_degree": 0, "tool": "Brush", "version": "$("$BRUSH" -V)"}
J
cat "$DIR/splat.json"
python3 "$CHECK" "$VIEWS"                                  # now also checks the splat count and file
shasum -a 256 "$DIR/${FOREST}_forest.ply"
