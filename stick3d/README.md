STICK3D (2026-12-30): user: "it looks robotic, from now on make it like the videos I like, at their quality". Real 3D stick figures with three.js in headless Chromium (same harness as gods3d).
Setup: mkdir g3; copy stick3d/* there; npm i three@0.170.0; node render.mjs still boulder_test 1,4 540 960 out/t_ ; node render.mjs clip jobs.json (jobs: scene,t0,dur,W,H,out,crf), 2 processes.
Speed: 1080x1920 ~0.65 s/frame per process -> 33 s Short ~6 min with 2 processes. 540x960 previews 0.16 s/frame.
stick.js: Stick(name,col) = white capsule stickman (hip/spine/chest/head + 2-segment arms/legs) with a glowing colour headband (identity) and a name sprite above; run(f,phase), fall(f,u); corridor(); SCENES.boulder_test.
Look: dark world, white figures, key light from the camera side + blue back light, hemisphere fill, soft shadows, fog, bloom/ACES/FXAA from engine.js Stage.
NEXT: more poses (jump, climb, slip, push, crawl), face-free heads, camera moves per beat, simultaneous lanes in 3D (side by side in depth), ragdoll-like falls, labels with % under the name.
STORY01 (2026-12-30, user: "look at the videos, there's a story, it doesn't have to be about many traits: e.g. a heavy poor guy who always eats, they laugh at him, he wants to prove he can, and he succeeds"):
 ONE protagonist (orange headband), story in shots: s_couch (eats) -> s_laugh (street, 4 point and laugh, HAHA bubbles) -> s_decide (burger in the bin, fists) -> s_run x4 montage DAY 1/30/120/365 (fatify(k) shrinks, rain, fall + get up, day/night) -> s_race (passes the others, breaks the tape) -> s_race endcam (the laughers stand with heads down).
 Jobs: jobs_story01_a/b.json (2 processes, ~5 min total at 1080x1920). Captions + HAHA bubbles: story_ov.py (cairo over the decoded video). Sound: stsfx.py (munch, laughs, heartbeat, rain, steps, crowd, tape).
 Lessons: keep camera framing on the action (the DAY 30 fall shot cut him off), show the people who laughed in the final shot.
MIDNIGHT01 (2026-12-31, VIDEO 1, published): mid.js scene 'midnight' = 4 climb a clock tower side by side at the same time, real-time countdown to 00:00 (MID=30 s), camera frames all climbers still in the race (span from min/max height, smoothed),
 % sprites per head (pctSprite, canvas texture updated only when the text changes), clockFace() canvas texture with moving hands, burst() fireworks (Points with gravity), icicles/rocket/kicked stone/wind gust/bell as SIMULTANEOUS dangers.
 NEW character Consistency (cyan): one hold per beat. Overlay mid_ov.py (title + digital countdown, pick chips, centre words, OUT stamps, end lines). Sound mmsfx.py + mmusic.py (tmusic variant, new bell riff) -> cmix.py -> mux.py.
 page.html now imports mid.js and ice.js; mid.js exports box/climb/flail/pctSprite/burst for other scenes.
ESCAPE06 (2026-12-31, VIDEO 2): ice.js scene 'ice' = 4 frozen in transparent ice blocks (iceBox: transparent box + edge lines) sliding toward a glacier edge at dusk; cracks() glowing crack polylines revealed by progress, shards() shatter,
 Money melts (scale y + puddle) and slides off, Talent kicks out + backflip into a crevasse, Madness headbutts out with an ice helmet and runs off blind, Hard Work taps one spot every beat -> front slab splits off and falls.
 Camera: wide on 4 lanes, punch-in on the lane with the event (camFocus). Overlay ice_ov.py (EDGE: x m meter, tap counter), sound isfx6.py (sfx only, 128 grid).
 LOOK LESSON: a bright white snow world washed the white figures out completely -> dusk palette (dark blue ground, orange sky band) keeps white stickmen readable.
