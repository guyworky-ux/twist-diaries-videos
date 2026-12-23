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
gods_story11.py = Gods11 Sisyphus chains Death (draw_chain(): procedural steel chain links with prog/broken animation). examples/sisyphus_img. Capture 2026-12-09: tiled 800x450 capture works; add a 1 s wait after the cover JS before the first screenshot (first tile can come back black). stitch.py now writes to the episode folder - edit D (tool-results path of the session) and the output folder at the top.
Avoid: Nekyia amphora Munich 1494 (black-figure nudity at crotch), Patinir Charon (nude Charon) - use its right-hand hell/Cerberus side only.
gods_story12.py = Gods12 Orpheus & Eurydice (all-image; OUT0 = outro starts at the "Follow" line; brueghel image brightened in load()). examples/orpheus_img.
Capture 2026-12-10 (faster): stay on a commons.wikimedia.org tab, resize_window 800x600, inject one fixed <img> (helpers show(url,w,h)/tile(x,y) via JS), place the image on a virtual canvas (e.g. 1600x1153) and screenshot each 800x600 tile at scale 1 (4-6 per browser_batch OK). Make sure rows/cols overlap (last tile offset = canvas-800/600) - no gaps. st.py name W H suf:x:y ... stitches the tool-results blobs (edit D). Bad crops avoided: Bergler Orpheus & Maenads (semi-nude maenads), Watts Orpheus & Eurydice; Brueghel/Francken underworld have bare figures - crop only fire/faces (hades.jpg = Francken faces cropped above Persephone's neckline, shown with draw_fit).
Upload 2026-12-10: vidiq_video_upload localFile + curl to storage.googleapis.com works (no GitHub needed). Studio comments still 403 (not signed in).

## 2026-12-11 (Long02 + Gods13)
gods_long02.py = Long02 builder (gods_long.py + "council of Olympus" graphic: 13 thrones in 2 rows lighting up per chapter, OUTSIDE row for ch 14; card "N / 13" or "THE FINAL TWIST"; specials count (12 vs 13 at a word), statues (13 statue icons), sub (waits until the council graphic ends), end). shots_long02.py (+ BOOMS list used by long_audio.py). examples/long02_img.
TTS SPEED-UP: tts_long.py is ~0.3x realtime on one core. Use tts_part.py (per-line .npy cache, run 2 processes on different chapter lists with OMP_NUM_THREADS=1) then tts_join.py -> voice.wav + timing.json. 84 lines in ~8 min.
Long render speed this time: ~6-20 fps per worker (13:41 video rendered in ~20 min with 2 workers). Output was 900 MB (CRF 22 + grain): vidiq localFile upload handled it fine (no GitHub needed).
Thumbnail: push the JPG to main (thumbs/), vidiq_upload_image with the raw.githubusercontent URL -> imageId -> thumbnailImageId in draft_create; then reset main to README only.
gods_story13.py = Gods13 Fenrir/Gleipnir (s_six stacked numbered list on dark manuscript; TINT for B&W art). examples/fenrir_img. Capture: 800x600 viewport, overlay <img> with show(k,w,h,ox)/tile(y) -> 3 tiles (y 0,600,750) = 800x1350 vertical frame.
Quota: the other channel's task uses 2 of the 3 daily vidIQ uploads (~08:03 and ~08:43 UTC), so Twist Diaries gets only 1 upload per Pacific day.
Avoid: Frolich "Fenrir and Vidarr" (nude Vidarr), Ephesus engraving lower half (nude workman), Waterhouse Apollo & Daphne left half (crop to Apollo only), Klimt Pallas Athene lower-left (tiny nude figure).

## 2026-12-12 (Gods14)
gods_story14.py = Gods14 Metis swallowed / Athena born from Zeus's head (all-image; s_metis procedural title card; s_axe = "craziest part" card then Houasse axe crop with white flash). examples/athena_birth_img.
CROP NOTE: foc()/F() assume crop width fraction = 1/z, which is only right when the image aspect matches the frame. For a LANDSCAPE image in a vertical frame use draw_img(cr,name,t,a,b,z0,z1,px0,px1,py0,py1) with px=(fx-c/2)/(1-c), c=(H_img*1080/1920/W_img)/z - otherwise the face drifts to the edge.
st2.py = st.py with D for any session (glob *-suffix.jpg) and tiles at x:y; capture: show(k,w,h,ox,oy)+tile(x,y) overlay <img> on a commons tab, 800x600 viewport, overflow hidden -> 800x600 shots.
Avoid: Louvre F32 amphora photo (blurry), Ingres Jupiter & Thetis below Zeus's chin (Thetis side-breast) - use only the top 800x600 tile.

## 2026-12-13 (Gods15)
gods_story15.py = Gods15 Death of Baldur. NEW G(name,t,a,b,fx0,fy0,z0,fx1,fy1,z1) = exact focus for ANY image aspect (replaces foc/F) + V() shot wrapper. eckp.jpg = Eckersberg padded at the bottom with a blurred mirrored band so the face near the bottom edge can be centred. examples/baldur_img.
Capture: overlay <img> on a commons tab with show(k,w,h)+T(x,y), 800x600 viewport; preview candidates with a 3x2 object-fit grid first. Full-size image tiles must be scale 1 screenshots.
Render time: ~70 s for a 60 s Short (2 workers). Set timing.json total to ~59.4 to keep the Short under 60 s.

## 2026-12-14 (Gods16)
gods_story16.py = Gods16 Tantalus feeds Pelops to the gods (card() black "craziest part/twist" helper, water() procedural rippling pool that can rise/drain, TANTALUS->TANTALIZE crossfade). examples/tantalus_img (taraval = Taraval Feast of Tantalus, Hermes+chains left, Zeus+baby Pelops centre; assereto = top 600 px only; langetti; demeter = De Morgan; map = Cotovicus 1619). Reused kronos zeus.jpg, long02 frieze.jpg, long02 k_hell.jpg.
Capture: overlay <img> with show(k,w,h)/T(x,y) on a commons tab, 800x600 viewport, 4-6 scale-1 tiles per browser_batch, st2.py (D now this session's tool-results).
Avoid: Krauss "Pélops ressuscité" engraving (nude), Kaselowsky Tantalus & Sisyphus (nude), "De val van Tantalus" (nude), Ribera-manner Tántalo (nude), Assereto lower half (loincloth/legs).
Build: tts.py first (build.sh no longer runs TTS), then ./build.sh am_fenrir 1.0 out.mp4 (~90 s for a 56 s Short).

## 2026-12-15 (Long03 + Gods17)
gods_long03.py = Long03 "How Every Son of Zeus Died" (gods_long02 + "THE SONS OF ZEUS" fate board: Zeus box, 11 son boxes in 2 rows, current one glows, past ones show son-of-mother + red fate tag (STARS, TARTARUS, BATHTUB...); card "N / 11", last card "11 / 11 · THE FINAL TWIST"). shots_long03.py has SONS list. thumb03.py (flipped Reni pyre crop, 3 lines). examples/long03_img (Urania's Mirror ursa/gemini/perc = Sidney Hall plates, great PD constellation art; flax = Flaxman Sarpedon; icarus = Bruegel).
Render: 13:10 video, 2 workers, ~22 min (slower while TTS/Short ran). 885 MB -> vidiq localFile upload fine. Thumbnail via GitHub raw URL -> vidiq_upload_image -> thumbnailImageId (then reset main).
gods_story17.py = Gods17 Thor at Utgard-Loki (horn gauge horn(), procedural serpent() ring around a planet, water() falling tide). examples/thor_utgard_img (Doepler, E. Boyd Smith, Huard, Rackham, Aivazovsky, Bay of Fundy CC0).
Capture: S(k,fx) helper sizes any image to 1350 px tall and centres fraction fx; tiles T(0,0),(0,600),(0,750). NEVER pass scale<1 to screenshots used as images (saved scaled).
Avoid: Reni "Rape of Deianira" top half (bare breast) - use only lower tile (Nessus); Frolich "Thor and Elli" (nude-looking Thor); Cellini Perseus below the chest; Fontana dei Dioscuri (nude statues); Rijksmuseum "Odysseus in de onderwereld" print (nudes); Doré Minos lower-left souls (nudes); Urania's Mirror Hercules (bare buttocks) - only the Cerberus/branch tile.

## 2026-12-16 (Gods18)
gods_story18.py = Gods18 Persephone & the pomegranate (snowfall(), petals(), desat() helpers; all-image). examples/persephone_img (Rossetti Proserpine = low-res source; Crane Fate of Persephone = flowers left / Hades right fx 0.73; Codrus kylix BM E82 Hades+Persephone; Rembrandt abduction; Reymond Ceres enamel; Bruegel Hunters in the Snow; Leighton Return of Persephone with Hermes; Eleusis Telesterion CC0). Reused long02 k_hell, k_zeusface.
Capture: show(k,w,h)+T(x,y) overlay on a commons tab, 800x600 viewport, scale-1 tiles (a scale 0.3 batch had to be redone). Build ~96 s. Upload: localFile curl, published 1st Twist upload of the Pacific day (other channel used 1).
Avoid: Hans von Aachen "Raub von Proserpina" (nude), Vergina "Hades abducting Persephone" fresco (bare torso), Eleusis votive relief with Triptolemos (nude youth).

## 2026-12-17 (Gods19)
gods_story19.py = Gods19 Sekhmet & the red beer (Book of the Heavenly Cow). New helpers: redwater() rising blood-red pool, tint() multiply colour wash, drunk camera wobble (rotate) in s_drunk. examples/sekhmet_img (MET Sakhmet CC0, Tomb of Roy Ra, Nefertari Ra-Horakhty top only, Naville Hathor cow, Karnak Ptah-chapel Sekhmet, Munich GL 67 head (landscape 800x600 -> draw_fit), Turin beer jar CC0, Nile wheat field, Heavenly Cow KV62 (small, draw_fit), MET Hatshepsut CC0).
Capture: S(k,fx,h) + T(x,y) overlay on a commons tab, 800x600 viewport, 3 scale-1 tiles (0,0)(0,600)(0,750) per vertical image, 2 images per browser_batch. Build ~2 min.
Studio comments still 403 in the built-in browser (not signed in).

## 2026-12-18 - NEW 3D STYLE (Gods20 + Long04) -> folder gods3d/  ** USE THIS FOR ALL NEW VIDEOS **
Real animated 3D, free, no GPU: three.js in headless Chromium (software WebGL). Blender (pip bpy 5.x) installs but is far slower here (EEVEE 9 s / Cycles 3 s per frame for an EMPTY cube at 720x1280).
Setup: mkdir g3; copy gods3d/* there; npm i three@0.170.0 (node_modules next to it); pip download anny --no-deps, unzip the wheel, `python3 bake_bodies.py <wheel>/anny/data/mpfb2` -> assets/{titan,hero,goddess}.{json,bin} (MakeHuman/MPFB2 bodies, CC0).
engine.js = bodies + skinning + pose() (bone directions in character space) + hair/beard clumps + armour shells + materials (star, lava, rock, petrify, metal, cloth, sea, terrain...) + sky/terrain/particles/puffs/bolts + bloom/ACES/FXAA post.
scenes.js = characters Zeus Kronos Atlas StarGod(Uranus) Goddess Heracles Cyclops, helmet(), weapons, pose library P, walk(), cam(), and SCENES: atlas_low/face/wide, sky_drop, war_wide, army, zeus_bolt, strike, tartarus, gate, abyss, garden, swap, deal, apples, trick, hera_face, perseus, petrify, vertebra, uranus, kronos_sickle, kronos_throne, olympus, cyclopes, hundred, poseidon, hades, styx, zeus_young, standoff, prometheus, altar, rockstorm, lots, isles, thumb. Every scene works in 9:16 and 16:9 (x.v = vertical); opt {"alt":1} = mirrored, closer, reversed camera.
Preview: node render.mjs still scene1,scene2 1.5 360 640 out/v_ ; python3 sheet.py sheet.jpg 6 out/*.jpg. Final: node render.mjs clip jobs.json (jobs: scene,t0,dur,W,H,out,crf,opt; skips finished files). Run 2 processes; NEVER wait with `pgrep -f jobs.json` in the same command line (it matches itself).
Speed (2 cores): 1080x1920 ~0.6-1 s/frame overall -> 57 s Short ~25 min; 1600x900 ~0.35 s/frame. MSAA is 4x slower, FXAA is used instead.
Short composer: gods3d_short.py <clipdir> <out.mp4> (needs script.json -> tts.py, shots.json [[t0,t1,scene,scene_t0]], gods_audio.py): small white sentence subtitle at top + big orange 2-4 word captions at 67%. Add a third arg "t,t,t" for stills.
Long composer: gods_long04.py (= gods_long.py) + shots_long04.py: "@clip" = 3D clip with automatic variations on reuse (mirror/zoom/offset), other names = paintings; "two sides" war board. Only use paintings with a known licence.
NEXT IDEAS: add new characters/scenes per myth (Norse, Egyptian: jackal/falcon heads, pyramids, desert), feet-on-ground walk cycles, facial expression targets (mpfb2 targets/expression), softer faces.
Avoid: Dore "Dis" engraving (tartarus.jpg) - Satan eating a soul.

## 2026-12-19 (Gods21, 3D) - Medusa / Asclepius
New in gods3d/scenes.js: snakeObj() (dynamic writhing scaled snake, set(fn) per frame), snakeHair(g) (Medusa hair, up(t,grow)), Medusa(), Athena(), Asclepius(), rod() (staff + snake), shieldObj(), sword(), vial(0 poison|1 life), smoothShell() (robes are now a proper smooth tunic with gold neckline), moonTemple() set.
New scenes: medusa (opt far), maiden, athena, curse (hair -> snakes at 0.75 s), statues, mirror (live Medusa reflection rendered into Perseus' shield; do NOT use opt alt), vials (opt f:l|r), gift, revive (dead man sits up 0.7-2.1 s), souls, smite (bolt at 0.55 s), apollo, ophiuchus, staff (opt close). perseus now holds the new snake head.
jobs_gods21.py = shot table -> shots.json + low-res (jlo*) and final (j21*) job files: render low-res first (3 min for the whole Short), check a sheet, then final (~11 min with 2 workers). gods3d_short.py cuts() is now generic (IM = impact offsets per scene) and drops the big caption to y 1520 for 'mirror'.
Setup fix: run `mkdir -p assets out` before bake_bodies.py.
Never clone/replace shared body normals: shell geometries share body.nor, clone the attribute before computeVertexNormals (else NaN black bodies).
Comments: Twist Diaries is reachable in the built-in browser via avatar > Switch account. Studio newest-first URL: .../comments/inbox?filter=[{"isDisabled":false,"isPinned":true,"name":"SORT_BY","value":"SORT_BY_NEWEST"}] (URL-encoded); screenshots there can be blank, get_page_text works.

## 2026-12-20 (Gods22, 3D) - Icarus / Daedalus / Labyrinth
New in gods3d/scenes.js: wings(g,{span,rows}) (3 feather rows; up(flap,dihedral,t,meltStart,reveal): feathers detach after meltStart or grow in with reveal), featherFall(), sunObj(), skySea() set, FLY(flap) pose + pin(g,x,y,z) (pins a bone to a point for flying bodies), brickM() brick walls, corridor() labyrinth corridor set with torches, mazeSet() (23x23 maze, MZ grid), crownObj(), ball() yarn, threadM() glowing thread, shellObj(r,{glass}) spiral seashell, antObj(), table() set, bathSet(). Characters: Minos, Daedalus, Icarus, Theseus, Minotaur (bull head = SDF hull).
New scenes: icarus_sun (opt hook|melt|far), fly_pair, icarus_fall, maze, takeoff, yarn, minotaur, ariadne, thread_walk (opt out), duel, minos (opt stand | shell:1|2), prison (gate drops at 0.45 s), workshop, shell, ant (opt close), daedalus (opt model = maze model), bath (opt pour), crown.
jobs_gods22.py = shot table. Low-res preview 3.5 min, final ~15 min with 2 workers. Big captions go to y 1520 for atlas_wide/mirror/bath/ant.
Watch out: walk() pushes a leg through the kilt of the titan body when seen from the front (looks bad) - use P.hero stance for front shots of big bodies. A point light behind glass washes out small objects.
Upload: localFile curl to storage.googleapis.com works (own 2-line resumable script).

## 2026-12-21 (Gods23, 3D) - Achilles' heel
New in gods3d/scenes.js: Achilles() (glowing gold-fresnel skin = invulnerable, gold cuirass + helmet), Paris(), Hector(), bowObj() (hold with rot [0,0,0], bow plane faces forward), arrowObj(glow) (glow trail cone), burst() additive impact sphere (keep small!), shieldOn(g), POSE_A (shield+spear stance), riverSet().
New scenes: achilles (opt hook|bounce|far: spears/arrows bounce off with flashes), thetis (opt solo | dip | rise | glow | heel (+spot = red pulse); baby = hero body x0.3 hung upside down from Thetis' hand, positioned each frame from g.wp('hand_r'); heel/glow cameras are computed from the hand), troy (walls + towers + torches, Achilles walking away), hector (duel), paris (bow shot from a wall, release 1.05 s), arrow_heel (glowing arrow hits the heel at 0.7 s), achilles_fall, scroll (parchment unrolls; opt roman = gold laurel), tendon (marble statue, glowing Achilles-tendon tube revealed 1.2-2.4 s; opt close).
Composer IM now includes hector .85, arrow_heel .7, paris 1.05. Render 25 shots 1080x1920 ~22 min with 2 workers; compose 3.5 min. Comments: Studio needs avatar > Switch account > Twist Diaries first (403 "Oops" otherwise); get_page_text is empty at first, read document.body.innerText after 5 s.
Upload: vidiq_video_upload localFile (88 MB) works directly, no GitHub needed.

## 2026-12-22 (Long05 + Gods24, 3D) - Monsters / Hydra
New in gods3d/scenes.js (block "LONG05 / GODS24"): swampSet(), hydraObj({n,L,r}) (9 writhing necks + 2 hidden regrow necks; up(t,{cut,cutK,grow,lunge})), club(), torchObj(), crabObj(m) (walking legs, snapping claws; star material = constellation), Typhon() (lava titan) + 30 shoulder snakes + 4 leg coils, echidna (Medusa body + huge snake tail).
New scenes: hydra (opt hook | far | regrow: neck 3 cut at .7 s, two grow back | fire: Iolaus torch burns the stump), crab (opt close), cancer (star crab constellation), bury (boulder drops on the immortal head at .85 s), poison (arrows dipped in glowing green venom, tips glow after 1.2 s), burning (Heracles in the poisoned robe, green+orange fire), typhon (opt close), echidna. hydra_heads exists but frames it badly - use hydra {hook:1}.
Long05 builder: gods_long05.py (= gods_long04 + "MONSTER FAMILY TREE" board: Typhon+Echidna -> children/grandchildren, chapters 9-13 switch to "monsters from other families"; card "N / 14"). Clips for long videos rendered at 1280x720 (5 s, ~100 s each with 2 workers) and upscaled - fine.
IMAGES 2026-12-22: upload.wikimedia.org from the container answers 429 (rate limit) after 1-2 files even with 16-36 s gaps -> got only 6. Reliable route = built-in browser on a commons tab: resize_window 800x600, overlay <img id=cap> via show(url,w,h) + T(x,y), screenshot scale 1, then st2.py (D = this session's tool-results). Plan crops: zoom in (show at 2400-2600 px wide) on the detail you need instead of capturing the whole object.
Avoid: Böcklin "Odysseus und Polyphemus" right half (nude giant) - only the boat (left 900 px); Perrier "Aeneas and the Harpies" lower half (nudity) - only the top-right sky; Blake Cerberus bottom strip (naked gluttons) - crop top 70 %; Palaeoloxodon_falconeri_skull_female.JPG is a confusing close-up - use "Skull and mandibula of Elephas Falconeri, Sicily, AM Syracuse" (frontal, Zde CC BY-SA 4.0).

## 2026-12-23 (Gods25, 3D) - Apollo kills the Cyclopes / Admetus / drunk Fates
New in gods3d/scenes.js (block "GODS25"): ApolloG() character, cowObj(o) (stylized cow: capsule body, head group N, horns, 4 swinging legs, tail; up(t,{walk,graze,ph})), meadow() sunset pasture set.
New scenes: herd (opt far | twins + td = calves pop in with bursts from td s), apollo_shoot (Apollo shoots a glowing arrow at a Cyclops at the forge, release 1.15 s, hit 1.45 s, Cyclops falls; opt hit = camera on the Cyclops, hit at .55 s), fates (three Fates at the stone table with wine cups, swaying drunk, glowing thread; opt close).
render.mjs still now takes an optional 6th arg = opt JSON. gods3d_short.py cuts(): boom on apollo_shoot hits.
Render: 27 shots 1080x1920 took ~33 min with 2 workers this time (slower than before); compose 3.3 min.
Studio comments: the reliable route is now https://studio.youtube.com/channel/UC3bZLFtnnYCkg7sQfvW4lKA/comments/inbox?authuser=1 (the channel_switcher only lists FiveDownRanks; the YouTube home page barely renders while the pane is hidden).
