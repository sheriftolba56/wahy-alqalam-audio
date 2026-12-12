#!/bin/bash
# usage: to_mp3.sh <wav> <page-number> ; prints one JSON line
set -e
wav="$1"; n="$2"
out="/downloads/audio/wahy-alqalam/pages/page-$(printf %04d "$n").mp3"
t0=$(date +%s.%N)
ffmpeg -nostdin -hide_banner -loglevel error -y -i "$wav" -ac 1 -ar 24000 -codec:a libmp3lame -b:a 48k "$out"
t1=$(date +%s.%N)
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out")
size=$(stat -c%s "$out")
conv=$(awk -v a="$t0" -v b="$t1" 'BEGIN{printf "%.2f", b-a}')
printf '{"page":%d,"file":"page-%04d.mp3","duration_sec":%s,"bytes":%s,"convert_sec":%s}\n' "$n" "$n" "$dur" "$size" "$conv"
