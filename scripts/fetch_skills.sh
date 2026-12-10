#!/usr/bin/env bash
# Fetches the official Remotion agent skills into .claude/skills (not committed: third-party text).
# Run once per fresh checkout: bash scripts/fetch_skills.sh
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
git clone -q --depth 1 https://github.com/remotion-dev/skills.git "$tmp/remotion"
for d in "$tmp"/remotion/skills/*/; do
  name="$(basename "$d")"
  rm -rf ".claude/skills/$name"
  cp -r "$d" ".claude/skills/$name"
done
ls .claude/skills
