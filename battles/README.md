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
