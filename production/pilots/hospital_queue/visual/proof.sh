#!/usr/bin/env bash
# Inputs: preview directory, clean 72f HQ02 plate, output folder
set -euo pipefail
mkdir -p "$3"
tmp=$(mktemp -d)
if [[ ! -f "$1/HQ02-072.png" ]]; then
  ffmpeg -v error -i "$2" -vf "select='eq(n,0)+eq(n,71)'" -fps_mode passthrough "$tmp/%d.png"
  cp "$tmp/1.png" "$tmp/HQ02-072.png"
  cp "$tmp/2.png" "$tmp/HQ02-143.png"
fi
for f in 000 071 072 143 144 179 187 188 209 239 240 299 300 344 383 384 430 483 503 504 530 531 549; do
  frames=("$1"/HQ*-"$f".png "$tmp"/HQ*-"$f".png)
  frame=${frames[0]}
  if [[ ! -f "$frame" ]]; then frame=${frames[1]}; fi
  name=$(basename "$frame" .png)
  convert "$frame" -thumbnail 324x576 -gravity South -background '#112931' -splice 0x38 -fill '#ffd08b' -font DejaVu-Sans-Bold -pointsize 19 -annotate +0+8 "${name/-/    f}" "$tmp/$name.jpg"
done
sheet() {
  local output=$1 grid=$2 files=()
  shift 2
  for f in "$@"; do files+=("$tmp"/HQ*-"$f".jpg); done
  montage "${files[@]}" -background '#061a20' -tile "$grid" -geometry +4+4 -quality 93 "$output"
}
sheet "$3/contact.jpg" 4x3 000 071 179 188 209 240 344 430 483 504 531 549
sheet "$3/cuts.jpg" 4x4 071 072 143 144 187 188 239 240 299 300 383 384 503 504 530 531
