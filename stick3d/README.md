STICK3D (2026-12-30): user: "it looks robotic, from now on make it like the videos I like, at their quality". Real 3D stick figures with three.js in headless Chromium (same harness as gods3d).
Setup: mkdir g3; copy stick3d/* there; npm i three@0.170.0; node render.mjs still boulder_test 1,4 540 960 out/t_ ; node render.mjs clip jobs.json (jobs: scene,t0,dur,W,H,out,crf), 2 processes.
Speed: 1080x1920 ~0.65 s/frame per process -> 33 s Short ~6 min with 2 processes. 540x960 previews 0.16 s/frame.
stick.js: Stick(name,col) = white capsule stickman (hip/spine/chest/head + 2-segment arms/legs) with a glowing colour headband (identity) and a name sprite above; run(f,phase), fall(f,u); corridor(); SCENES.boulder_test.
Look: dark world, white figures, key light from the camera side + blue back light, hemisphere fill, soft shadows, fog, bloom/ACES/FXAA from engine.js Stage.
NEXT: more poses (jump, climb, slip, push, crawl), face-free heads, camera moves per beat, simultaneous lanes in 3D (side by side in depth), ragdoll-like falls, labels with % under the name.
