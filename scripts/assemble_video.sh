#!/usr/bin/env bash
set -euo pipefail
frames=${1:-exports/frames}
fps=${2:-30}
out=${3:-exports/preview.mp4}
audio=${4:-}
mkdir -p "$(dirname "$out")"
if [[ -n "$audio" ]]; then
  ffmpeg -y -framerate "$fps" -i "$frames/%06d.png" -i "$audio" -c:v libx264 -pix_fmt yuv420p -crf 18 -preset medium -c:a copy -shortest "$out"
else
  ffmpeg -y -framerate "$fps" -i "$frames/%06d.png" -c:v libx264 -pix_fmt yuv420p -crf 18 -preset medium "$out"
fi
