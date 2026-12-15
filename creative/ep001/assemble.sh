#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/output"
printf "file '%s'\n" part{000,027,065,084,127}.mp4 > timeline.txt
ffmpeg -v error -y -f concat -safe 0 -i timeline.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart EP001_F3_TH.mp4
ffmpeg -v error -y -i EP001_F3_TH.mp4 -vf scale=540:960:flags=lanczos -c:v libx264 -preset veryfast -crf 21 -c:a copy -movflags +faststart EP001_Mobile_TH.mp4
