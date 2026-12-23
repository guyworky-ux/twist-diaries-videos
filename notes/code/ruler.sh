#!/bin/bash
# ruler.sh clip out.jpg t1 t2 ... : frames at 640x360 with x ruler every 160 source px, tiled 3 wide
f=$1;o=$2;shift 2;i=0;L=""
for t in "$@"; do ffmpeg -v error -y -ss $t -i $f -frames:v 1 -vf "scale=640:360,drawgrid=w=53.33:h=360:t=1:c=yellow@0.6,drawtext=fontfile=/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf:text='t=$t':x=4:y=330:fontsize=22:fontcolor=yellow:box=1:boxcolor=black" /tmp/claude-0/r$i.png; L="$L -i /tmp/claude-0/r$i.png"; i=$((i+1)); done
ffmpeg -v error -y $L -filter_complex "xstack=inputs=$i:layout=$(python3 -c "
n=$i;print('|'.join(f'{(k%3)*640}_{(k//3)*360}' for k in range(n)))")" $o
