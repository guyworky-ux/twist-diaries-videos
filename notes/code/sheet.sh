#!/bin/bash
# sheet.sh name  (in /home/claude/w/c) -> ../sh/name.jpg, 24 frames
f=$1; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f.mp4); fps=$(python3 -c "print(min(2,24/$d))")
ffmpeg -v error -y -i $f.mp4 -vf "fps=$fps,scale=320:-2,drawtext=fontfile=/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf:text='%{pts\:hms}':x=4:y=4:fontsize=20:fontcolor=yellow:box=1:boxcolor=black,tile=6x4" -frames:v 1 ../sh/$f.jpg
