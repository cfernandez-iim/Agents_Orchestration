#!/usr/bin/env bash
# Check that every agent directive is complete and every skill is well-formed.
set -uo pipefail
cd "$(dirname "$0")/.."

fail=0
warn=0

echo "── Agent directives ──"
REQUIRED=("## Directive" "## Definition of done" "## Inputs" "## Outputs" "## Must" "## Must never" "## Escalate to a human when" "## Output format")

for d in agents/*/; do
  name="$(basename "$d")"
  f="$d/CLAUDE.md"
  if [ ! -f "$f" ]; then
    echo "  ✗ $name — no CLAUDE.md"; fail=$((fail+1)); continue
  fi
  missing=""
  for s in "${REQUIRED[@]}"; do
    grep -qF "$s" "$f" || missing="$missing $s"
  done
  if [ -n "$missing" ]; then
    echo "  ✗ $name — missing:$missing"; fail=$((fail+1))
  elif grep -qF '`[unassigned]`' "$f"; then
    echo "  ⚠ $name — no owner assigned"; warn=$((warn+1))
  else
    echo "  ✓ $name"
  fi
done

echo
echo "── Skills ──"
for d in skills/*/; do
  name="$(basename "$d")"
  if [ ! -f "$d/SKILL.md" ]; then
    echo "  ✗ $name — no SKILL.md"; fail=$((fail+1)); continue
  fi
  head -1 "$d/SKILL.md" | grep -q '^---$' || { echo "  ✗ $name — no YAML frontmatter"; fail=$((fail+1)); continue; }
  grep -q "^name: $name$" "$d/SKILL.md" \
    || { echo "  ⚠ $name — frontmatter name does not match folder"; warn=$((warn+1)); continue; }
  echo "  ✓ $name"
done

echo
echo "── Cross-references ──"
# Anthropic-bundled skills — available in Claude, not versioned here.
BUNDLED=" docx pptx pdf xlsx skill-creator dataviz "

# every skill named in an agent directive exists, or is bundled
for f in agents/*/CLAUDE.md; do
  for s in $(grep -oP '(?<=\*\*Skills used\*\* \| )[^|]*' "$f" | grep -oP '(?<=`)[a-z0-9-]+(?=`)' || true); do
    if [ -d "skills/$s" ]; then continue; fi
    case "$BUNDLED" in
      *" $s "*) echo "  · $(basename "$(dirname "$f")") uses bundled skill '$s' (not versioned here)" ;;
      *) echo "  ⚠ $(basename "$(dirname "$f")") references skill '$s' which is not in skills/"; warn=$((warn+1)) ;;
    esac
  done
done
# config referenced by agents exists
[ -f config/iim-agent-config.json ] && python3 -c "import json;json.load(open('config/iim-agent-config.json'))" 2>/dev/null \
  && echo "  ✓ config/iim-agent-config.json is valid JSON" \
  || { echo "  ✗ config/iim-agent-config.json missing or invalid"; fail=$((fail+1)); }

echo
if [ "$fail" -gt 0 ]; then
  echo "FAILED — $fail error(s), $warn warning(s)"; exit 1
else
  echo "OK — 0 errors, $warn warning(s)"
fi
