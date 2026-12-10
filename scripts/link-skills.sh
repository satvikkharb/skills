#!/bin/sh
# Symlink every skill into the local agent skill folders. Existing real folders are left alone.
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd)
for dest in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
  mkdir -p "$dest"
  find "$repo/skills" -name SKILL.md -not -path '*/deprecated/*' | while read -r file; do
    src=$(dirname "$file")
    target="$dest/$(basename "$src")"
    if [ -e "$target" ] && [ ! -L "$target" ]; then
      echo "skipped (already exists): $target"
      continue
    fi
    ln -sfn "$src" "$target"
    echo "linked: $target"
  done
done
