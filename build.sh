#!/bin/bash
# usage: ./build.sh <voice> <speed> <out.mp4>
set -e; cd "$(dirname "$0")"
python3 tts.py $1 $2 | head -1
python3 gods_story_v3.py cuts; python3 gods_audio.py
N=$(python3 -c "import json,math;print(math.ceil(json.load(open('timing.json'))['total']*30))"); H=$((N/2))
(python3 gods_story_v3.py render 0 $H p1.mp4 & python3 gods_story_v3.py render $H $N p2.mp4 & wait)
printf "file p1.mp4\nfile p2.mp4\n" > list.txt; ffmpeg -y -loglevel error -f concat -i list.txt -c copy video.mp4
ffmpeg -y -loglevel error -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-15:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart $3
ls -la $3
