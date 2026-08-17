#!/usr/bin/env bash
# Package a skill (or all skills) into dist/<name>.skill for upload to Claude.
set -euo pipefail
cd "$(dirname "$0")/.."

mkdir -p dist

package() {
  local name="$1"
  local src="skills/$name"
  [ -d "$src" ] || { echo "  ✗ $name — no such skill in skills/"; return 1; }
  [ -f "$src/SKILL.md" ] || { echo "  ✗ $name — missing SKILL.md"; return 1; }
  rm -f "dist/$name.skill"
  ( cd skills && zip -rq "../dist/$name.skill" "$name" -x "*.DS_Store" "*/.git/*" )
  printf "  ✓ %-28s %s\n" "$name" "$(du -h "dist/$name.skill" | cut -f1)"
}

if [ $# -gt 0 ]; then
  for n in "$@"; do package "$n"; done
else
  echo "Packaging all skills:"
  for d in skills/*/; do package "$(basename "$d")"; done
fi

echo
echo "Built into dist/. Upload the .skill files to your Claude account to publish."
