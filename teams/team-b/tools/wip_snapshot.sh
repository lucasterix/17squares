#!/usr/bin/env bash
# Team B work-in-progress backup: snapshot the current run directory (all worker
# files, tracked or not) to the separate branch origin/codex/team-b-wip.
#
# Safety properties:
# - uses a temporary index (GIT_INDEX_FILE); the real index, HEAD, the working
#   tree and codex/team-b are never modified;
# - fast-forward pushes only (never --force); a rejected push is logged;
# - respects .gitignore, skips PDFs and files larger than 5 MB;
# - WIP snapshots are NOT claims and NOT reviewed; codex/team-b + PR remain the
#   only reviewed checkpoints.
#
# Usage: bash teams/team-b/tools/wip_snapshot.sh [run-dir]   (from repo root)
set -u
cd "$(git rev-parse --show-toplevel)" || exit 1
RUN="${1:-teams/team-b/runs/20260922-01}"
REF=refs/heads/codex/team-b-wip
STAMP="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

TMPIDX="$(mktemp)"
trap 'rm -f "$TMPIDX"' EXIT
export GIT_INDEX_FILE="$TMPIDX"
git read-tree HEAD || { echo "$STAMP read-tree failed"; exit 1; }
# (no ':(exclude)' pathspec: Git Bash path conversion mangles it on Windows)
git add -A -- "$RUN" 2>/dev/null
# drop PDFs and oversized files from the snapshot index
git diff --cached --name-only HEAD -- "$RUN" | while IFS= read -r f; do
  case "$f" in *.pdf) git rm -q --cached -- "$f"; continue ;; esac
  if [ -f "$f" ] && [ "$(stat -c %s "$f" 2>/dev/null || echo 0)" -gt 5242880 ]; then
    git rm -q --cached -- "$f"
  fi
done
N="$(git diff --cached --name-only HEAD -- "$RUN" | wc -l)"
[ "$N" -gt 0 ] || { echo "$STAMP nothing new relative to HEAD"; }
TREE="$(git write-tree)"
unset GIT_INDEX_FILE

git fetch -q origin "+$REF:refs/remotes/origin/codex/team-b-wip" 2>/dev/null
PREV="$(git rev-parse -q --verify refs/remotes/origin/codex/team-b-wip)"
HEADC="$(git rev-parse HEAD)"
if [ -n "$PREV" ] && [ "$(git rev-parse "$PREV^{tree}")" = "$TREE" ]; then
  echo "$STAMP unchanged ($PREV)"; exit 0
fi
PARENTS=()
[ -n "$PREV" ] && PARENTS+=(-p "$PREV")
if [ -z "$PREV" ] || ! git merge-base --is-ancestor "$HEADC" "$PREV"; then
  PARENTS+=(-p "$HEADC")
fi
MSG="WIP snapshot of $RUN at $STAMP (base $(git rev-parse --short HEAD)); not a claim, not reviewed"
COMMIT="$(git commit-tree "$TREE" "${PARENTS[@]}" -m "$MSG")"
if git push -q origin "$COMMIT:$REF"; then
  git update-ref refs/remotes/origin/codex/team-b-wip "$COMMIT"
  echo "$STAMP pushed $COMMIT"
else
  echo "$STAMP push rejected (non-fast-forward or network); snapshot commit $COMMIT kept locally"
fi
