#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
src="${1:-$HOME/What-if-Thailand/episodes/EP001/v1.4/g5/output/56cb1bf/EP001-G5.mp4}"
[[ $(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames -of csv=p=0 "$src") == 1080,1920,3480 ]] || exit 1
fc-list :lang=th family | grep 'Noto Sans Thai' >/dev/null || { echo "Install Noto Sans Thai first"; exit 1; }
ffmpeg -n -i "$src" -i EP001-G6-R2-Mix.wav -map 0:v:0 -map 1:a:0 -vf ass=EP001-G6-R2-TH.ass -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -c:a aac -b:a 224k -movflags +faststart EP001-G6-R2-1080p.mp4
ffmpeg -v error -xerror -i EP001-G6-R2-1080p.mp4 -f null -
