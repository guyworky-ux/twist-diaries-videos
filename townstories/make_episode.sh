#!/bin/bash
# TOWN STORIES pipeline: story.py -> finished 1080x1920 MP4.  usage: bash make_episode.sh  (run in a folder with story.py)
# needs: /home/claude/tts (Kokoro model), /home/claude/g3 (three.js harness with town.js, render_town.mjs), /home/claude/w2 (v.py, mux.py)
set -e
python3 tts.py am_liam .9                                  # 1 narration (same narrator every episode: Kokoro am_liam, Apache-2.0)
python3 timeline.py                                         # 2 gaps/pauses -> timeline.json
python3 jobs.py                                             # 3 shot list (2 camera setups per line) -> jobs + cuts.json
cd /home/claude/g3 && rm -f out/tw[0-9]*.mp4
node render_town.mjs clip jta.json & node render_town.mjs clip jtb.json; wait
ls out/tw[0-9][0-9][0-9].mp4 | sed "s/.*/file '&'/" > out/lt.txt && ffmpeg -v error -y -f concat -safe 0 -i out/lt.txt -c copy out/townraw.mp4
cd - >/dev/null
python3 audio.py                                            # 4 original score + synced sfx + mix
python3 captions.py /home/claude/g3/out/townraw.mp4 /home/claude/g3/out/townov.mp4   # 5 sentence box + word-by-word big captions
python3 /home/claude/w2/mux.py mix_raw.wav episode.mp4 /home/claude/g3/out/townov.mp4   # 6 -14 LUFS, AAC
python3 qa.py episode.mp4                                   # 7 contact sheet every 3 s for review
