#!/bin/bash
# Makes tools/out/promo.mp4. Needs Chrome, ffmpeg and: pip install playwright numpy scipy
set -e; cd "$(dirname "$0")"; mkdir -p ../out
python3 sound.py; python3 film.py run 0 855 v.mp4; cd ../out
ffmpeg -v error -y -i v.mp4 -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart promo.mp4
echo "tools/out/promo.mp4 is ready"
