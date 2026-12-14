#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p ../../../exports/prism-film
for attempt in 1 2 3; do
  if node run.mjs render; then
    python3 -B publish.py
    exit 0
  fi
  sleep 3
done
exit 1
