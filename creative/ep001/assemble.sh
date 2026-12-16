#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/output/v2"
printf "file '%s'\n" part{000-027,027-031,031-065,065-084,084-127,127-135}.mp4 > timeline.txt
ffmpeg -v error -y -f concat -safe 0 -i timeline.txt -i ../mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart EP001_V2_F3_TH.mp4
ffmpeg -v error -y -i EP001_V2_F3_TH.mp4 -vf scale=540:960:flags=lanczos -c:v libx264 -preset veryfast -crf 21 -c:a copy -movflags +faststart EP001_V2_Mobile_TH.mp4
ffmpeg -v error -y -i EP001_V2_Mobile_TH.mp4 -vf scale=360:640 -c:v libx264 -profile:v baseline -level 3.0 -preset veryfast -b:v 410k -maxrate 520k -bufsize 820k -pix_fmt yuv420p -c:a aac -b:a 64k -ac 1 -movflags +faststart EP001_V2_Lite.mp4
