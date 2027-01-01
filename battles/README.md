!!! USER DECISION 2027-01-01 EVENING (he said: "terrible song choice, the videos are getting weaker, you don't do what I tell you, look at the videos I liked"). THIS WINS OVER THE TASK PROMPT AND EVERYTHING BELOW:
 STYLE from 2027-01-02 on, BOTH videos: like his liked Visual Mind Animation / Simply Animated shorts ("Don't judge too early" youtube.com/shorts/uFfBw93MOWs, "Don't Forget The First Man" Qzi2X9FRB-4, "Hard Work Beats Money" vS8BYQWDlJM):
  ONE emotional hero story (1 protagonist, the others are a crowd/background), cinematic 3D camera (low angles, slow push-ins, close-ups of the hero), dark moody world with one colour accent,
  ONE big caption at the top that poses the question (e.g. "WHY WOULD HE DO THAT?"), almost no other text, NO percentages, NO name labels over heads, NO pick chips, NO bars/counters, NO stamps.
  "Don't judge too early" (31 s): a lone soldier runs into the arrow rain with a flag while the others hide and doubt him; he plants the flag; the ones who doubted follow. "First Man": the man at the bottom lifts everyone over a wall; at the top they reach down and pull him up.
 SOUND: the sound on his favourite references is X-COOL! (Instrumental - Ultra Slowed). Recommend THAT to him for every video (or ELECTROSOULS for a country video); cut the action to its slow heavy beat. Do NOT cycle through his song list any more.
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
COUNTRY ENGINE (2026-12-24): country.py = fighters (load(ADM0_A3) outline from ne.json + flag from flags/<iso>.svg, cfig() with v.py limbs/face), arena() with raw value tags, layout() that keeps fighters apart, fight(), flyout(), hits() = monotone hit events from shares a to shares b (last hit lands exactly on the data).
 Film file per video (c01.py = first): DATA dicts at the top, share() computes percentages of the countries still in the arena; SC/END beats at 128 BPM. python3 c01.py data | still out.png <beats...> | big out.png <beat> | r <f0> <f1> part.mp4
 Work dir needs: ne.json (ne_50m), flags -> flag-icons/flags/4x3, Anton font. csfx.py = sound from the events (imports c01), cmusic.py = variant of music_angry (new riff, key +2, 24 bars). Change film import names for the next video.
 Mix: ALWAYS cmix.py on music days. Friday/Saturday = sfx only (no music).
 c02.py (Nordic, 5 fighters): fight(S=..,gap=..) for 5 fighters (S=1.0 gap=186), keep=('isl',) keeps a 0% fighter on stage until its KO, under=f(c,xs) draws a special BEHIND the fighters (trees, spotlight). Tall countries: load(...,box=250). Norway: keep=.5 drops Svalbard.
 New specials in country.py: zap() electricity/energy, notes() music/Eurovision, trees() forests, hearts() happiness.
 Loudness: ffmpeg loudnorm single pass came out at -15 on a 33 s sfx track and AAC 192k overshot +4 dB; scale+limit in numpy (pyloudnorm) to -14 with 0.6 ceiling and AAC 256k -> -13.9 LUFS, TP -1.8. 45 s renders in ~4 min on 2 cores (3 processes).
LESSONS FROM COUNTRY01 (user, 2026-12-24: "boring video, and the music is too loud"). Apply in every next country battle:
 MUSIC: always mix with cmix.py (music 12 dB under the hits + ducking on every hit). The old mix (music*0.42) was 2 dB LOUDER than the hits.
 BORING, what was wrong in Country01: frame 1 was 4 fighters bobbing at 25% (no action); rounds 1-2 had the obvious result (Japan biggest coast, Korea smallest population),
  the first real surprise came only at 18 s; ~10 identical punches per round; every round looked the same; 45 s was too long for what happened.
 RULES NOW: 30-38 s. Frame 1 = a hit already landing + a percentage jumping. The FIRST round must be an upset (the small one wins or the favourite falls) and its knock-out lands by ~4 s.
  Rounds ~6 s, at most 6 hits each, every round has its own special move from country.py tied to the stat: wave() coast/ocean, money() GDP/tourism/prices, crowd() population,
  stamp() on every knock-out; add a new special for any new stat. Never two rounds where the expected country wins. If the honest data gives no upset, pick other countries/stats.

TRAIT CHALLENGES (stacked panels), since 2026-12-24: flood.py + flood_sfx.py = "Who Survives The Flood?" https://www.youtube.com/shorts/MTZvcEHwP0Y (41.8 s, 129 BPM, biggest moment at 29.8 s).
           flood.py imports v.py (same folder). Four rooms, one character each, room()/pipe()/water()/tag()/bubble(); FN = what each character does per beat; LV = its % over time.
           python3 flood.py still out.png <beat> ...   and   python3 flood.py r <first frame> <last frame> part.mp4
Characters: luck = purple dice, money = green coin with $ eyes, talent = gold star, work = orange with a yellow helmet (the hero), kid = light blue.
INSPIRATION FROM THE USER'S REFERENCES (2026-12-25: "take inspiration from what I sent you"). Borrow the TECHNIQUE, never their content, characters, title or design:
 1) Short "CaseOh's Timing Is ACTUALLY INSANE" (CaptainEpicMoments, 63 s, ~186K likes): a fixed white caption BAR with one bold teaser line that stays on screen
    the whole video (theirs: "... timing has to be studied") -> ours: a persistent bar between the question at the top and the arena, e.g. "ICELAND'S FALL HAS TO BE STUDIED".
    Captions pop word by word in big bold caps with ONE key word in a highlight colour -> our round/KO labels: pop word by word, highlight the stat word.
    Comedy comes from TIMING: an action, a beat of silence, then the punchline -> before each big KO: freeze ~0.3 s (sound drops out), then the hit + stamp.
    Title ends with emoji (💀😭) -> our titles may end with 1-2 emoji when it fits (keep the countries first).
 2) Reference with 'X-COOL! (Instrumental - Ultra Slowed)': ultra-slowed phonk mood -> our own music (cmusic.py) slower and heavier (~70-80 BPM feel, deep 808, cowbell), mixed with cmix.py.

INSPIRATION FROM THE USER'S LIKED VIDEOS (2026-12-25, he asked: look at the relevant videos I liked on both channels and take inspiration). Technique only, never their story, lines, characters, title, design or footage.
 A) COUNTRY VIDEOS: Vexorian, "EVERY COUNTRY IN EUROPE GOT THEIR EMPIRE BACK" (59 s, 6M views in 3 days, youtube.com/shorts/63gtrsGQRzU) = same channel as the look reference 70xjxRKQQAI. "Escalating roster":
    0-2 s ONE simple rule for the whole map, said in one sentence by a country in close-up (theirs: everyone gets their empire back) -> we need our own new rule every time;
    then 2 s vignettes, a different pair of countries each time testing the rule with one short line;
    middle: one country is missing / silent, then a big transformation (new costume, its colour floods the map) = the music drop;
    then a fast montage of sword duels on the beat; last 3 s: the camera pans to an even bigger opponent nobody expected = cliffhanger.
    Many countries appear in the background (25+), so viewers look for their own. Cut every 1-2 s, snap zooms, whip pans. Costume + headwear per country.
 B) TRAIT VIDEOS (made with the user in chat): Simplified Visuals, "Motivation vs Discipline vs Obsession" (36 s, 905K in 6 days, youtube.com/shorts/d_nnZq4XSnQ): 4 lanes, one goal, a 0-100 m meter per lane,
    the same 3 obstacles for everybody but a different reaction per character, short speech bubbles, one lane fails, restarts at "Day 1" and comes back transformed; ending question "which one are you?".
    Also liked: "He Won Everything. And Lost." (DisciplineByAK, 5.4M), "What If You Were the Only One Who Looked Up?" (Simply Wordless, 27M).
 COMMON to all of them: the rule or question is understood in 2 s, something new every 1-2 s, a transformation in the second half, and an ending that makes people comment.
 SOUND FACT: Battle01 (15K views, best on the channel) uses ELECTROSOULS by HARDX, NX!ZE & HRXSTAL, confirmed on its Shorts page. The user dislikes music made by Claude in code.
USER'S REFERENCE 2026-12-26 evening ("this is a good one"): "Hard Work Beats Money" by @SimplyAnimatedVisuals, youtube.com/shorts/vS8BYQWDlJM, 37 s, sound X-COOL! (Instrumental - Ultra Slowed).
 What it does (TECHNIQUE only, never its scenes/characters/title/design): ONLY 2 characters (Money top lane, Hard Work bottom lane), plain white stick figures with a small name label over the head, NO percentages/bars/UI clutter;
 dark moody minimal 3D-look world (black/grey blocks, small coloured lights, sparks, rain at the end), camera keeps moving with the climb, almost no text: the story is told by the picture.
 Money takes shortcuts (cash stairs, elevator, "VIP" doors), Hard Work is blocked, then climbs the long stairs with sparks; ending reversal: Money's shortcut ends at a ledge, Hard Work climbs past above him.
 APPLY in trait videos: fewer characters on screen (2-3), much less text and fewer labels, one clear goal (up / out / across), the camera follows the action, atmosphere (dark + lights + weather), calm build to one reversal. Our recent videos (Climb, Run, Mad) are busier than this: simplify.
USER'S SOUND LIST + ESCAPE IDEAS (sent 2026-12-26; replaces "his two songs"). Songs are RELEASED music: never inside our file; he adds them with "Use this sound" in the app. Each line = song he would use + the video idea he paired with it:
 S0N6F0RMYD34TH - Ultra Slowed  -> escape from PRISON (he says a video like this has 30M views)
 S0N6F0RMYD34TH - Original      -> escape from a POLAR BEAR CAVE
 S0N6F0RMYD34TH - Fatal Slowed  -> escape from a GIANT DRILL
 ELECTROSOULS - Best Part Slowed -> WHO ESCAPES THE PIT FIRST
 Murder In My Mind - Kordhell   -> who escapes the FROZEN LAKE
 That's What It Takes - Instrumental -> escape from the ICE
 Unstoppable - Sia              -> (no idea attached yet)
 USE: VIDEO 2 (stick-figure) = "WHO ESCAPES FIRST?" series: Talent / Money / Luck / Hard Work (or new characters) each try to escape the same danger, live % of "chance to escape", the underdog wins with a twist. Engine: flood.py (stacked rooms, water level) is the closest start: rooms -> cells / cave / pit / ice. Cut the action to the song's tempo he named (look up its BPM; e.g. slowed versions ~70-90 BPM) so the hits land on his beat when he adds it. In the message to him say which song from this list fits that video.
COUNTRY03 (2026-12-26, c03.py + csfx03.py): new specials inside c03.py: dam() hydropower torrent, trophy() titles/cups, sun() solar, drip() final gag; posx() = fighter x at any beat (flyout from the real spot);
 layout override lo/hi=AX+165 so S=1.3 fighters never leave the arena; bar() = CaseOh-style fixed teaser bar ("WAIT FOR BRAZIL..."); 0.3 s sound drop before every KO in csfx03.py; comeback round (enter={} + skip, fighter falls in).
MUX: mux.py sfx.wav out.mp4 parts... = concat + numpy loudness (-14 LUFS, 0.6 ceiling) + AAC 256k + ebur128 check, in one step (sfx-only days).
ESCAPE SERIES (VIDEO 2): esc01.py + esfx.py = "Who Escapes The Prison?" 90 BPM (B=0.667), 40 s, 4 stacked cells (cell/bars/lock/tag "ESCAPE CHANCE"), each character its own attempt and FAILED stamp,
 zoom into Hard Work's cell with a big escape meter, 99% -> tool breaks -> bare hands x3 -> white flash -> outside wall scene. Next escapes must change the place, tools, order of failures and the ending.
LIKED 2026-12-26: "Same roadblock. Different mindset." (axaxxin, 68M, 17 s): same obstacle shown twice, a sticker label "My POV" / "Bro's POV" on top -> one bold label per attempt.
 "In this town, everybody drinks Glow. Except me. | Ep 1" (stayvigil, 3.9M): first line = a strange rule + "except me", numbered episodes -> series numbering and an outsider hook.
MADNESS (new character, 2026-12-26, user: "add madness, aggressive, even blood or someone dies, but interesting"): v.py COL/NAME 'madness' (crimson, 16-point spiky head, spiral eyes, jagged grin = madface()),
 face 'dead' (X eyes) for every character, splat() cartoon blood pool, ghost() soul floating up. Madness = fast, chaotic, sabotages others, wins first... and dies by his own rush (esc02.py: headbutts the wall, jumps out on floor 10; climb02.py: kicks Talent off the cliff, throws rocks, snow cornice breaks at 100%).
 Keep it cartoon (no gore detail); advertiser note: stylised blood is usually fine for ads but realistic gore is not.
LONG COUNTRY TOURNAMENT (Sunday, since 2026-12-27): isl.py = 1920x1080 tournament (4 groups of 4 + final). The portrait country arena is drawn in the middle with translate(OX,OY);
 left panel = group card (KOs crossed out, crown), right panel = stat card (round, stat, ranked values, OUT), source line at the bottom. Timeline = narration: isl_script.py lines -> isl_tts.py (Kokoro) -> wtx.py (whisper words)
 -> KO lands on the word 'out'/'knocked'/'<winner>' (KOW dict). Recap cards between groups, 'pick your winner' countdown before the final. New specials: city() density, gust() wind, green() renewables.
 Sound: isfx.py (hits/specials/cheers + voice track), imusic.py (86 BPM variant of cmusic, no shouts/screeches so it sits under a voice), imix.py (music 12 dB under sfx + duck on hits, bed -8 dB under the voice, -14 LUFS). Renders ~20 fps per process on this box (5:22 in ~8 min).
SUNDAY REVIEW 2026-12-27 LESSON: arena formats with big fighters hold 62-82% stayed-to-watch; stacked panels / lanes / chases 50-58%. Countries held better than recent trait videos. Next trait videos: ONE big scene, big figures, a gag every ~2 s, one small % per head.
ESCAPE02 (esc03.py): one cave scene, camera zoom on the hero, bear() with breath/eyes/mouth/swat/hug/sneeze, hero moves only on the snore exhale; 'freeze' beat with sound drop + heartbeat; sneeze blast ending; outside cliffhanger (second bear's eyes).
PATIENCE01 (pat01.py, 2026-12-28): new characters via v.COL/NAME update + fig2() wrapper (draws extras at the head position fig() returns): Patience (teal, SIT pose, 'sleep' eyes, aura), Confidence (blue, sunglasses).
 pcs2()/colx() replace v.pcs inside fight() so non-fighting events (a rush, a miss with power MISS) can move the %; arena narrowed (v.AX=110, v.AW=800) so the edge fighter stays off the Shorts buttons. sky()/rain()/bolt()/flash() = thunderstorm rooftop. Music: pmusic.py (cmusic variant, 18 bars).
ESCAPE03 (esc04.py, 2026-12-28): mine shaft, drill() with descending tip tipy(b), camera zoom 1.2 around (480,1150) for bigger figures, new character Fear (lilac, jitter). Surface scene with rope rescue. Sound esfx4.py (90 BPM).
DISCIPLINE01 (dis01.py, 2026-12-29): volcano lava arena; new character Discipline (fig2 headband). New: cracks(CR list of (beat, fighter) -> crack at that fighter's x), hole()+falldown()+splash() = fall THROUGH the floor into lava (instead of flyout), collapse() = whole floor band falls except one pillar, jumpy() stomp jumps. Running gag via the bar counter. dmusic.py = pmusic variant.
ESCAPE04 (esc05.py, 2026-12-29): pit cross-section with a sliding lid (lidx(b), dark(b) = light shrinks over time), new character Curiosity (antenna), crack-glow reveal in the dark, outside cliffhanger "PIT 2". Zoom 1.22 around the floor so figures are big (place the title over the upper pit).
TRAIN01 (tr01.py, 2026-12-30): moving-world arena: scenery streams left (sky() mesas parallax, poles(), train() car + wheels + sleepers), arena2() = translucent columns ending at the roof so the world shows through; new character Laziness lying flat (lazy(): fig rotated pi/2, head right, pillow + nightcap capon()); beam() gantries sweeping at GS px/s with passb() = beat a beam passes any x (dodges timed per fighter: LIMBO pose, jumps); tunnel() portal + darkness. Sound trsfx.py (clack on the beat, snore, horn, tunnel roar), music tmusic.py.
ESCAPE05 (esc06.py, 2026-12-30): frozen lake side view with water under the ice, ice() segments minus HOLES opening over time, BREAK = floes that bob/tilt, sink() + bubbles under the ice, plank bridging, run-on-water with step splashes, camera pull-back reveal (zm) at the end. 130 BPM grid. Sound esfx6.py.
PICK HOOK (user idea 2026-12-30: "add at the start 'who do you pick?'"): esc06.py picks() = first ~1.5 s "WHO DO YOU PICK? / COMMENT YOUR NUMBER" + 4 numbered colour chips popping on the beat over the running action, a number badge on every % tag, and "DID YOUR PICK MAKE IT?" near the end. Comment driver: use it in every new trait video (numbers 1-4 in the same order as the chips), and ask viewers in the description "Pick 1, 2, 3 or 4".
SIMULTANEOUS RACE (user 2026-12-30: "boring, I want a simultaneous competition, look at the videos I sent"): lake2.py + lsfx.py. ALL characters compete AT THE SAME TIME in stacked lanes (like Simplified Visuals 4 lanes, Varkyn rockfall, Hard Work Beats Money):
 same danger in every lane at the same beat (here the ice breaking behind all of them + hole A + gap B at the same x), each reacts differently, progress bar per lane, OUT stamps, placements 1ST/2ND at the finish, number circle per lane + "WHO DO YOU PICK?" opening.
 NEVER again a sequential story (one character after the other) for trait videos: that is what made Escape05 v1 boring.
