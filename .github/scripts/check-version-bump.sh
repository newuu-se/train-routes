#!/usr/bin/env bash
# PR check: if anything in <dir> changed against main, <dir>/VERSION must be a new X.Y.Z,
# because published releases are never edited.
# Usage: check-version-bump.sh <dir> <tag prefix>   (for example: timetable timetable-v)
set -euo pipefail

dir="$1"
prefix="$2"
version="$(cat "$dir/VERSION")"

[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "::error::$dir/VERSION '$version' is not X.Y.Z"; exit 1; }

if ! git diff --quiet origin/main...HEAD -- "$dir" \
   && git rev-parse -q --verify "refs/tags/$prefix$version" > /dev/null; then
  echo "::error::$dir changed but $prefix$version already exists: bump $dir/VERSION"
  exit 1
fi
