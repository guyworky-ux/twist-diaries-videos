#!/bin/bash
# usage: dl.sh id...
for id in "$@"; do
  [ -s $id.mp4 ] && continue
  for res in 1080_1920 2160_3840 1920_1080 3840_2160 1440_2560 720_1280 1280_720 2560_1440 4096_2160 1080_1350 1080_1080; do
    for fps in 30 25 24 60 50 29.97 23.98 59.94; do
      pre=hd; case $res in 2160*|3840*|1440*|2560*|4096*) pre=uhd;; 720_*|1280_*) pre=hd;; esac
      [ "$res" = "720_1280" -o "$res" = "1280_720" ] && pre=hd
      u="https://videos.pexels.com/video-files/$id/$id-${pre}_${res}_${fps}fps.mp4"
      code=$(curl -s -o /dev/null -w "%{http_code}" -I "$u")
      if [ "$code" = "200" ]; then curl -s -o $id.mp4 "$u"; echo "$id $res $fps"; break 2; fi
    done
  done
  [ -s $id.mp4 ] || echo "$id FAIL"
done
