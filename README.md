# Twist Diaries – free gods-Shorts engine (cloud)
Files: godsgfx.py (drawing helpers), gods_story_v3.py (example story: Kronos – image shots + procedural shots, word-by-word captions, camera kicks, whip transitions),
gods_audio.py (procedural music + SFX + ducking), tts.py (Kokoro TTS, usage: python3 tts.py <voice> <speed>, reads script.json), build.sh <voice> <speed> <out.mp4>.
Images go in img/<name>.jpg (1152x2048 vertical captures from the built-in browser). examples/kronos_img = Gods03 images.
New episode: write script.json, capture images into img/, copy gods_story_v3.py -> gods_storyNN.py and change the shot table (build()), titles and cuts(); point build.sh at it.
gods_story04.py = Gods04 Pandora (all-image episode, wexact() for case-sensitive word timing). examples/pandora_img = its images.
Capture tip: the built-in browser returns a 1152x2048 file only when the screenshot comes right after a navigate in the same browser_batch (navigate -> cover JS -> screenshot scale 1); a lone screenshot gives 576x1024.
gods_story05.py = Gods05 Loki/Mjolnir (all-image episode; shot() helper with F()/foc() to zoom on a fraction point of an image, wtime words without punctuation). examples/loki_img = its images.
Notes: browser screenshots must be scale 1 (scaled ones are saved scaled). Pollinations returned a sign-up page on 2026-12-03 (no free images) - skip it.
gods_story06.py = Gods06 Odin's eye (TINT set = sepia-tints grayscale engravings; s_wed text-morph ending). examples/odin_img = its images.
Capture tip 2: put only ONE navigate+JS+screenshot triple per browser_batch - several full-size screenshots in one batch exceed the device-bridge size limit.
The channel's RSS feed (fetch('/feeds/videos.xml?channel_id=...') from a youtube.com tab) lists titles + publish times when the Shorts page renders blank.
vidIQ free limit = 3 YouTube uploads per vidIQ account per Pacific day, shared with the other channel's task - the evening Gods run often hits it.
gods_story07.py = Gods07 Isis poisons Ra for his secret name (all-image; s_names stacked labels, s_spell end list fades under outro). examples/isis_img = its images.
Commons API from a thumb.wikimedia.org tab needs the full URL https://commons.wikimedia.org/w/api.php?origin=*&... (relative fetch fails there).
gods_story08.py = Gods08 Arachne vs Athena (s_rage two-phase shake shot, s_scandal stacked list, s_name word-chain ending; outro at TOTAL-2.4 so the last reveal stays readable). examples/arachne_img = its images.
Capture tip 3 (2026-12-06): in the built-in browser a 576x1024 viewport on a raw upload.wikimedia.org image page triggers mobile emulation and the layout viewport expands to the image width (screenshot shows the image tiny). Use resize_window 768x1366 instead (>=768 = no mobile emulation): screenshot is 768x1366 at dpr 1 - the engine scales it fine. For a zoomed detail set the img to position:fixed with explicit left/top/width/height (max-width:none). Thumbnail sizes must be standard (e.g. 1920px-...); 2400px returns HTTP 400.
Studio comments inbox in the built-in browser returns "you don't have permission" (not signed in to the channel account).
gods_story09.py = Gods09 King Midas (draw_gold(): gold transformation spreading from a point with shimmer edge; sparkles(); T() text helper; outro at TOTAL-2.0). examples/midas_img = its images. Capture tip 4: a cover-crop JS helper with FX/FY/Z (focus fraction + zoom) on the raw image page gives exact detail crops; preview a painting first with img width=768px + screenshot scale 0.6 to spot nudity before choosing crops.
