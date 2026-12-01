# Twist Diaries – free gods-Shorts engine (cloud)
Files: godsgfx.py (drawing helpers), gods_story_v3.py (example story: Kronos – image shots + procedural shots, word-by-word captions, camera kicks, whip transitions),
gods_audio.py (procedural music + SFX + ducking), tts.py (Kokoro TTS, usage: python3 tts.py <voice> <speed>, reads script.json), build.sh <voice> <speed> <out.mp4>.
Images go in img/<name>.jpg (1152x2048 vertical captures from the built-in browser). examples/kronos_img = Gods03 images.
New episode: write script.json, capture images into img/, copy gods_story_v3.py -> gods_storyNN.py and change the shot table (build()), titles and cuts(); point build.sh at it.
