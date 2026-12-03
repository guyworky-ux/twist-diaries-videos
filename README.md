# Twist Diaries – free gods-Shorts engine (cloud)
Files: godsgfx.py (drawing helpers), gods_story_v3.py (example story: Kronos – image shots + procedural shots, word-by-word captions, camera kicks, whip transitions),
gods_audio.py (procedural music + SFX + ducking), tts.py (Kokoro TTS, usage: python3 tts.py <voice> <speed>, reads script.json), build.sh <voice> <speed> <out.mp4>.
Images go in img/<name>.jpg (1152x2048 vertical captures from the built-in browser). examples/kronos_img = Gods03 images.
New episode: write script.json, capture images into img/, copy gods_story_v3.py -> gods_storyNN.py and change the shot table (build()), titles and cuts(); point build.sh at it.
gods_story04.py = Gods04 Pandora (all-image episode, wexact() for case-sensitive word timing). examples/pandora_img = its images.
Capture tip: the built-in browser returns a 1152x2048 file only when the screenshot comes right after a navigate in the same browser_batch (navigate -> cover JS -> screenshot scale 1); a lone screenshot gives 576x1024.
gods_story05.py = Gods05 Loki/Mjolnir (all-image episode; shot() helper with F()/foc() to zoom on a fraction point of an image, wtime words without punctuation). examples/loki_img = its images.
Notes: browser screenshots must be scale 1 (scaled ones are saved scaled). Pollinations returned a sign-up page on 2026-12-03 (no free images) - skip it.
