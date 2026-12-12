#!/usr/bin/env bash
# Create a standalone marketplace outside the checkout for local installation.
set -eu
if [ "$#" -ne 1 ]; then
  echo "usage: bash scripts/package-codex.sh NEW_DIRECTORY" >&2
  exit 2
fi
root="$(cd "$(dirname "$0")/.." && pwd)"
dest=$1
mkdir -- "$dest"
mkdir -p "$dest/.agents/plugins" "$dest/skills"
cp "$root/.agents/plugins/marketplace.json" "$dest/.agents/plugins/"
cp "$root/plugin.json" "$root/LICENSE" "$dest/"
cp -R "$root/skills/harness-loop-graph" "$dest/skills/"
