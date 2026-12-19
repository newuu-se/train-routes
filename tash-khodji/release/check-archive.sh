#!/usr/bin/env bash
# Checks that tash-khodji.tar.gz in the current directory extracts to exactly the files
# in SHA256SUMS, under tash-khodji/, with the pinned bytes.
set -euo pipefail

sums="$(cd "$(dirname "$0")" && pwd)/SHA256SUMS"

out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT
tar -xzf tash-khodji.tar.gz -C "$out"

# Nothing besides the tash-khodji/ folder, and nothing extra or missing inside it.
diff <(ls -A "$out") <(echo tash-khodji)
diff <(ls -A "$out/tash-khodji" | sort) <(awk '{print $2}' "$sums" | sort)

(cd "$out/tash-khodji" && sha256sum --check --strict "$sums")
