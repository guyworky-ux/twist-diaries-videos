#!/bin/bash
# sheet.sh in.mp4 out.jpg [start] [dur] [fps]
in=$1; out=$2; ss=${3:-0}; t=${4:-60}; fps=${5:-2}
ffmpeg -v error -y -ss $ss -t $t -i $in -vf "fps=$fps,scale=240:-2,drawtext=fontfile=/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf:text='%{pts\:hms}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile=8x6" -frames:v 1 $out
