WHO GETS 100%? BATTLE ENGINE (channel renamed 2026-12-24, ex Twist Diaries, @WhoGets100)
First video: "He Lost 99 Times. Then Round 100" https://www.youtube.com/shorts/3XX0q9_piDk (41 s, made by v.py + sfx.py).
SETUP: pip install --break-system-packages cairocffi opencv-python-headless scipy numpy ; font Anton must be installed (fc-list | grep Anton). Run inside this folder.
v.py       the whole film: poses P(...), fig() draws a fighter, arena() draws the columns with live %, pcs()/fight() run a list of events
           (beat, attacker, victim, kind p/k/u/b, new percentages, power), burst/shake/coins/dust = effects, s1..s7 = scenes, SC = scene start beats (128 BPM).
           python3 v.py still out.png <beat> <beat> ...   contact sheet at those beats: LOOK at it before rendering
           python3 v.py r <first frame> <last frame> part.mp4   render; use two processes, then concat with -c copy. 41 s takes about 1 minute on 2 cores.
sfx.py     sound effects from the same event lists -> sfx.wav
music_angry.py  original hard phonk, 128 BPM, 39 s -> raw.wav (own composition; limit it and set the loudness with ffmpeg afterwards)
brand.py   profile picture and banner
COUNTRY BATTLES: a new film file that imports from v.py. New fighters = the country's real outline (from ../maps: world.py, flags) filled with its flag, plus the face(), arms and legs of fig(). WHO, COL and NAME are the dictionaries to replace. Percentages in the arena come from data, never invented.
