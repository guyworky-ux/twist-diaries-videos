MAP ENGINE (Twist Diaries, since 2026-12-23). First video: Map01 https://www.youtube.com/watch?v=SuRhYn8Ac3E (population), 5:16, built in about 12 min of rendering on 2 cores.
SETUP in an empty work dir (copy maps/* there):
 pip install --break-system-packages shapely pyproj cairosvg cairocffi kokoro-onnx soundfile faster-whisper scipy opencv-python-headless
 ne.json  <- nvkelso/natural-earth-vector geojson/ne_50m_admin_0_countries.geojson   ne10.json <- ne_10m_admin_0_countries.geojson
 pop.csv  <- datasets/population data/population.csv (World Bank)   c.json <- mledoze/countries countries.json (areas)
 flags/   <- git clone lipis/flag-icons, flags/4x3   tts/ <- kokoro-v1.0.onnx + voices-v1.0.bin (thewh1teagle/kokoro-onnx release model-files-v1.0)
STEPS: script.py (text, kind, data) -> tts.py (check the printed transcript) -> render.py st (2 stills per shot: LOOK at all) -> two processes "render.py go <even>" / "render.py go <odd>" -> mix.py -> ffmpeg concat shots + mix.wav, loudnorm -14 -> thumb.py.
OTHER METRICS: in world.py replace P (population) by the metric and K by total_area/total_metric; delete w.pkl to rebuild. s = sqrt(new/old) is the linear scale; the map is equal-area so sizes are true. Never fake a size, also not in the thumbnail.
SHOT KINDS: pair, world, scale (go = word where it starts to change, cmp/cmpat = comparison country), guess (3 s countdown), morph, final (index-specific captions: i==2 and i==31 in render.py), rank. Hard-coded shot indexes must be adapted for a new script.
