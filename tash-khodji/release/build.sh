#!/usr/bin/env bash
# Builds tash-khodji.tar.gz in the current directory from the files listed in SHA256SUMS.
# Needs GNU tar and coreutils (as on the ubuntu-latest runner used by the workflows).
set -euo pipefail

src="$(cd "$(dirname "$0")" && pwd)"
out="$PWD/tash-khodji.tar.gz"

# The trained policy depends on these exact bytes: refuse to package anything else.
(cd "$src" && sha256sum --check --strict SHA256SUMS)

stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT
mkdir "$stage/tash-khodji"
awk '{print $2}' "$src/SHA256SUMS" | while read -r name; do
  cp "$src/$name" "$stage/tash-khodji/"
done

# Fixed modes, order, owner and time, and gzip -n (no name or time in its header):
# the same files always give the same archive, so every release can be rebuilt byte for byte.
chmod 755 "$stage/tash-khodji"
chmod 644 "$stage/tash-khodji/"*
tar --format=gnu --sort=name --owner=0 --group=0 --numeric-owner --mtime='@0' \
  -C "$stage" -cf - tash-khodji | gzip -n -9 > "$out"
