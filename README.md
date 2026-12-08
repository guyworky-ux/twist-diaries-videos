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

## Long-form (16:9) - added 2026-12-08 (Long01 "Every Greek God Before Zeus Explained")
Files: tts_long.py (chaptered script JSON [{"ch","name","title","lines"}] -> voice.wav + timing.json, 1.9 s gap before each chapter card, 20 s end-screen tail),
gods_long.py (PIL frames -> ffmpeg; Ken-Burns shots from shots.py, chapter cards "N / 12", animated family tree after each card, lower-third labels, sentence subtitles with gold key words, specials: sub button / Saturday / word list / end screen),
shots_long01.py (copy to shots.py: SHOTS per line "img fx fy zoom | LABEL · subtitle", k_/p_ prefixed images = vertical -> blurred-bg fit mode; SPECIAL, TREE_HL, CH_IMG), long_audio.py (calm pad + drone, whoosh/boom on cards, ducked), thumbgen.py (1280x720 thumbnail variants).
Run: python3 tts_long.py am_fenrir 1.0 script.json; python3 long_audio.py; python3 gods_long.py render 0 H p1.mp4 & python3 gods_long.py render H N p2.mp4; concat; mux mix.wav with loudnorm I=-14.
Speed: ~4-5 fps per worker on this 2-core box (1080p, veryfast) -> a 15-min video renders in ~50 min. Quick check: python3 gods_long.py still <t> out.jpg.
Capture 2026-12-08: the built-in browser pane is only ~800x450, so emulating a bigger viewport just gets scaled down. Set resize_window 800x450 and TILE the image: JS positions the image on a virtual 1600x900 canvas (cols x rows of 800x450 tiles), screenshot each tile (4 screenshots in one browser_batch is fine at this size), then stitch.py <name> <cols> <blob-suffixes in tile order> (tool-results blob files; mtime order is NOT reliable, pass suffixes). Vertical Short frames: 1 col x 3 rows (800x1350).
UPLOAD WITHOUT GITHUB (2026-12-08): vidiq_video_upload with localFile {path,sizeBytes,contentType} returns a curl command; storage.googleapis.com IS reachable from this container, so run it here, then call vidiq_video_upload {uploadId} -> ready. No 95 MB limit. mcp.vidiq.com (image upload URL) is blocked by the proxy -> give thumbnails as a public URL instead.
Avoid: Winge "Thor wakes" and Collingwood "Thrym's wedding feast" show swastika-like sun symbols on belts/veils; Feuerbach Gaea, Blake Hecate, Blommer Freja = nudity.
gods_story10.py = Gods10 Thor dressed as a bride (Thrymskvida). draw_fit() = small images on blurred background; texts kept out of the caption band (y 1000-1350). examples/thor_bride_img.
