#!/bin/zsh
# Opens a fix's own branch in its own worktree, so the main working tree (and Luke's beta) is never touched.
#   zsh start-fix.sh <slug> <base-branch>
#   <slug>: lowercase words joined by hyphens, e.g. shelf-drag. Branch ls/fix-<slug>, folder night-run/wt/fix-<slug>.
#   <base-branch>: the branch the bug was found on. Never main, never ls/beta-2026-10-28.
# Prints the worktree path on its last line. Refuses (exit 2) rather than reuse or overwrite anything.
set -e
SKILL=${0:A:h:h}
APP=${SKILL:h:h:h}                      # .../Mushroom-Game/app (the main repo)
GAME=${APP:h}
SLUG=${1:-}; BASE=${2:-}
[[ -n $SLUG && -n $BASE ]] || { echo "Usage: zsh start-fix.sh <slug> <base-branch>"; exit 2; }
[[ $SLUG =~ '^[a-z0-9]+(-[a-z0-9]+)*$' ]] || { echo "REFUSED: slug '$SLUG' must be lowercase words joined by hyphens"; exit 2; }
case $BASE in
  main|master|ls/beta-2026-10-28) echo "REFUSED: never base a fix on $BASE"; exit 2 ;;
esac
git -C "$APP" rev-parse --verify --quiet "refs/heads/$BASE" >/dev/null || { echo "REFUSED: no local branch $BASE"; exit 2; }
BRANCH=ls/fix-$SLUG
WT=$GAME/night-run/wt/fix-$SLUG
git -C "$APP" rev-parse --verify --quiet "refs/heads/$BRANCH" >/dev/null && { echo "REFUSED: branch $BRANCH already exists (resume in $WT, or pick a new slug)"; exit 2; }
[[ -e $WT ]] && { echo "REFUSED: $WT already exists"; exit 2; }
mkdir -p "${WT:h}"
git -C "$APP" worktree add "$WT" -b "$BRANCH" "$BASE"
echo "base $BASE at $(git -C "$WT" rev-parse --short HEAD)"
echo "$WT"
