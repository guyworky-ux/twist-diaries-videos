# Twist Diaries long-form builder (16:9). Free: PIL frames piped to ffmpeg.
# Long04: 3D clips (clips04/*.mp4 from gods3d) + paintings
# usage: python3 gods_long.py render <f0> <f1> <out.mp4>   |  python3 gods_long.py still <t> <out.jpg>  |  python3 gods_long.py info
# Needs: timing.json (tts_long.py), shots.py (SHOTS per line, LABELS, TREE_HL, specials), img/*.jpg
import json, sys, math, random, subprocess, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from shots import SHOTS, SPECIAL, CH_IMG
import os, shutil
W, H, FPS = 1920, 1080, 30
TM = json.load(open("timing.json")); L = TM["lines"]; CH = TM["chapters"]; TOTAL = TM["total"]
GOLD = (255, 200, 70); WHITE = (255, 255, 255)
FS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_F = {}
def font(p, s):
    k = (p, s)
    if k not in _F: _F[k] = ImageFont.truetype(p, s)
    return _F[k]
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
END_T = L[-1]["start"]  # end screen begins with last line

# ---------- images ----------
IM = {}; BLUR = {}
def img(name):
    if name not in IM:
        im = Image.open(f"img/{name}.jpg").convert("RGB")
        w, h = im.size
        if w < 1500 and not name.startswith("k_") and not name.startswith("p_"):
            im = im.resize((int(w * 2), int(h * 2)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
        im = ImageEnhance.Contrast(im).enhance(1.08); im = ImageEnhance.Brightness(im).enhance(0.9)
        a = np.asarray(im).astype(np.float32); a[..., 0] *= 1.03; a[..., 2] *= 0.95
        IM[name] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return IM[name]
def blurbg(name):
    if name not in BLUR:
        im = img(name); w, h = im.size; s = max(W / w, H / h)
        b = im.resize((int(w * s) + 2, int(h * s) + 2)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(28))
        BLUR[name] = ImageEnhance.Brightness(b).enhance(0.45)
    return BLUR[name]
def shot_frame(sp, f):
    """sp=(name,fx,fy,z,mode,dz,dx) f=0..1 progress"""
    name, fx, fy, z, mode, dz, dx = sp
    im = img(name); w, h = im.size
    if mode == "fit":
        bg = blurbg(name).copy(); zz = lerp(1.0, 1.06, f) * z
        s = min(W * 0.94 / w, H * 0.94 / h) * zz; nw, nh = int(w * s), int(h * s)
        if nh > H * 1.05:  # tall: crop around fy
            fr = im.resize((nw, nh), Image.BILINEAR); y0 = int(clamp(fy * nh - H / 2, 0, nh - H)); fr = fr.crop((0, y0, nw, y0 + H)); nh = H
        else: fr = im.resize((nw, nh), Image.BILINEAR)
        bg.paste(fr, ((W - nw) // 2, (H - nh) // 2)); return bg
    zz = z * lerp(1.0, 1.0 + dz, f)
    s0 = max(W / w, H / h) * zz; cw = W / s0; ch = H / s0
    cx = fx * w + dx * w * (f - 0.5); cy = fy * h
    x0 = clamp(cx - cw / 2, 0, w - cw); y0 = clamp(cy - ch / 2, 0, h - ch)
    return im.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)

# ---------- 3D clips ----------
CLIPD = "/home/claude/g3/clips04/"; CDUR = {}; CS = {}
def cdur(n):
    if n not in CDUR: CDUR[n] = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",CLIPD+n+".mp4"],capture_output=True,text=True).stdout)
    return CDUR[n]
def clip_frame(sp, key, el, need):
    """el seconds into the shot; need = total seconds shown"""
    name = sp[0][1:]; var = sp[7]; D = cdur(name) - 0.05; rate = min(1.0, D / need); off = (D - need * rate) * (1.0 if var % 2 else 0.0)
    tgt = int((off + el * rate) * 30); st = CS.get(key)
    if st is None or tgt < st[1]:
        if st: st[0].kill(); st[0].wait()
        p = subprocess.Popen(["ffmpeg","-loglevel","error","-ss",f"{tgt/30:.4f}","-i",CLIPD+name+".mp4","-vf",f"scale={W}:{H}:flags=bicubic","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
        st = [p, tgt - 1, None]; CS[key] = st
        for k in [k for k in CS if abs(k - key) > 1]: CS[k][0].kill(); CS[k][0].wait(); del CS[k]
    while st[1] < tgt:
        b = st[0].stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        st[2] = b; st[1] += 1
    im = Image.frombytes("RGB", (W, H), st[2]) if st[2] else Image.new("RGB", (W, H))
    if var >= 1:
        if var % 2: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        z = 1.12 + 0.09 * min(var, 4) + 0.05 * el / need; cw = W / z; ch = H / z; x0 = (W - cw) * (0.5 + 0.1 * math.sin(var * 2.3)); y0 = (H - ch) * 0.35
        im = im.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)
    return im
# ---------- timeline of shots ----------
def parse(s):
    p = s.split("|"); lab = p[1].strip() if len(p) > 1 else None; t = p[0].split()
    name = t[0]; mode = "fit" if name.startswith(("k_", "p_")) else "cover"
    fx = float(t[1]) if len(t) > 1 else 0.5; fy = float(t[2]) if len(t) > 2 else 0.5; z = float(t[3]) if len(t) > 3 else 1.05
    if mode == "fit" and len(t) > 3: z = 1.0
    return [name, fx, fy, z, mode, 0.12, 0.0], lab
TL = []; USED = {}
rnd = random.Random(5)
for i, ln in enumerate(L):
    a = ln["start"] - (0.06 if i else 0); b = L[i + 1]["start"] - 0.06 if i + 1 < len(L) else TOTAL
    ch = [c for c in CH if c["ch"] == ln["ch"]]
    if i > 0 and ch and L[i - 1]["ch"] != ln["ch"]: a = ch[0]["card"] + 2.2
    specs = SHOTS[i]; n = max(len(specs), math.ceil((b - a) / 6.2)) if i + 1 < len(L) else 1
    for k in range(n):
        sp, lab = parse(specs[k % len(specs)]); sp = list(sp)
        if sp[0][0] == "@":
            v = USED.get(sp[0], 0); USED[sp[0]] = v + 1; sp.append(v)
        elif k >= len(specs):
            sp[1] = clamp(sp[1] + rnd.uniform(-0.2, 0.2), 0.1, 0.9); sp[3] *= 1.18; lab = None
        sp[5] = rnd.choice([0.10, 0.14, -0.08]); sp[6] = rnd.choice([0.0, 0.04, -0.04])
        TL.append((a + (b - a) * k / n, a + (b - a) * (k + 1) / n, sp, lab))
XF = 0.3
def one(j, t):
    a, b, sp, _ = TL[j]; need = b - a + XF
    if sp[0][0] == "@": return clip_frame(sp, j, max(0, t - a), need)
    return shot_frame(sp, (t - a) / max(0.01, need))
def base_frame(t):
    j = 0
    for k, x in enumerate(TL):
        if x[0] <= t: j = k
    a, b, sp, lab = TL[j]
    if t > b + XF: t = b + XF
    fr = one(j, t)
    if j > 0 and t - a < XF and a - TL[j-1][1] < 0.2: fr = Image.blend(one(j - 1, t), fr, ease((t - a) / XF))
    return fr, lab, a

# ---------- overlays ----------
VIG = None
def vignette():
    global VIG
    if VIG is None:
        y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        a = np.clip((d - 0.55) / 0.9, 0, 1) ** 1.6 * 200
        VIG = Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), a.astype(np.uint8)]), "RGBA")
    return VIG
GR = []
def grain(i):
    if not GR:
        r = np.random.default_rng(3)
        for k in range(6):
            n = r.integers(0, 255, (H // 2, W // 2), dtype=np.uint8)
            g = Image.fromarray(np.dstack([n, n, n, np.full_like(n, 14)]), "RGBA").resize((W, H)); GR.append(g)
    return GR[i % 6]

# subtitles: chunks of <=7 words
WORDS = []
for li, ln in enumerate(L):
    ws = ln["text"].split(); wt = [len(w) + (4 if w[-1] in ".?!" else 2 if w[-1] in ",:;" else 1) for w in ws]
    tot = sum(wt); t = ln["start"]; d = ln["end"] - ln["start"]
    for w, x in zip(ws, wt): dd = d * x / tot; WORDS.append([t, t + dd, w, li]); t += dd
CHUNKS = []; cur = []
for k, w in enumerate(WORDS):
    cur.append(w); nxt = WORDS[k + 1] if k + 1 < len(WORDS) else None
    if len(cur) >= 7 or (w[2][-1] in ".,?!:;" and len(cur) >= 3) or nxt is None or nxt[3] != w[3]:
        CHUNKS.append(cur); cur = []
def wtime(li, word):
    for w in WORDS:
        if w[3] == li and re.sub(r"[^\w]", "", w[2]).lower() == word.lower(): return w[0]
    return L[li]["start"]
SUBC = {}
def sub_img(ci):
    if ci in SUBC: return SUBC[ci]
    ch = CHUNKS[ci]; f = font(FB, 46); words = [w[2] for w in ch]
    sp = f.getlength(" "); wid = [f.getlength(w) for w in words]; tw = sum(wid) + sp * (len(words) - 1)
    im = Image.new("RGBA", (int(tw) + 60, 76), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 75), 14, fill=(0, 0, 0, 150))
    x = 30
    for k, (w, wd) in enumerate(zip(words, wid)):
        core = re.sub(r"[^\w']", "", w)
        prev = words[k - 1] if k else ""
        key = core.upper() in NAMES or (core[:1].isupper() and k > 0 and prev[-1:] not in ".?!:" and core not in ("I", "A"))
        d.text((x, 12), w, font=f, fill=GOLD if key else WHITE); x += wd + sp
    SUBC[ci] = im; return im
NAMES = set("ZEUS KRONOS TITANS TITAN URANUS GAIA RHEA CYCLOPES CYCLOPS TARTARUS OLYMPUS OTHRYS STYX NIKE KRATOS ZELOS BIA PROMETHEUS ATLAS MENOETIUS POSEIDON HADES HERA HESTIA DEMETER HESIOD HOMER HYGINUS PINDAR PLUTARCH AESCHYLUS CAMPE BRONTES STEROPES ARGES COTTUS BRIAREUS GYGES AEGIPAN CAPRICORN ARA PAN KUMARBI METIS HERACLES CRETE OCEANUS TETHYS THESSALY TITANOMACHY THUNDERBOLT PANIC".split())
def subtitle(fr, t):
    if t >= END_T - 0.1: return
    for ci, ch in enumerate(CHUNKS):
        if ch[0][0] - 0.05 <= t < ch[-1][1] + 0.05:
            s = sub_img(ci); fr.alpha_composite(s, ((W - s.width) // 2, H - 130)); return

def text_c(d, xy, txt, f, fill, stroke=0, sc=(0, 0, 0), anchor="mm"):
    d.text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sc)

def lower_third(fr, lab, age):
    if not lab or age > 4.0 or age < 0: return
    a = ease(age / 0.35) * (1 - ease((age - 3.5) / 0.5))
    if a <= 0.01: return
    parts = lab.split("·"); name = parts[0].strip(); sub = parts[1].strip() if len(parts) > 1 else ""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x = 90 - int((1 - a) * 60); y = 120
    f1 = font(FS, 54); f2 = font(FR, 28)
    w1 = f1.getlength(name); w2 = f2.getlength(sub)
    d.rectangle((x - 20, y - 14, x + max(w1, w2) + 30, y + (110 if sub else 74)), fill=(0, 0, 0, int(140 * a)))
    d.rectangle((x - 20, y - 14, x - 12, y + (110 if sub else 74)), fill=GOLD + (int(255 * a),))
    d.text((x, y), name, font=f1, fill=GOLD + (int(255 * a),))
    if sub: d.text((x + 2, y + 68), sub, font=f2, fill=(235, 235, 235, int(255 * a)))
    fr.alpha_composite(lay)

# ---------- chapter card + "two sides" war board ----------
LEFT = [("ZEUS",4),("POSEIDON",4),("HADES",4),("HERA",4),("DEMETER",4),("HESTIA",4),("STYX",5),("NIKE, KRATOS, BIA, ZELOS",5),("PROMETHEUS",6),("THE CYCLOPES",7),("THE HUNDRED-HANDERS",8),("AEGIPAN",9)]
RIGHT = [("KRONOS",4),("ATLAS",4),("MENOETIUS",4),("IAPETUS",4),("AND THE OTHER TITANS",4)]
PHASE = {4:("THE WAR BEGINS",.5),5:("THE FIRST ALLY",.46),6:("A TITAN DEFECTS",.48),7:("YEAR 10 - STILL NO WINNER",.5),8:("YEAR 10 - THE PRISONERS ARE FREE",.36),9:("THE OATH",.3),10:("THE LAST BATTLE",.22),11:("OLYMPUS WINS",.03),12:("THE PUNISHMENTS",.03)}
FATE = {11:["TARTARUS","?","?","TARTARUS","TARTARUS"],12:["TARTARUS","HOLDS THE SKY","THUNDERBOLT","TARTARUS","TARTARUS"]}
def draw_board(fr, chn, age, dur):
    a = ease(age / 0.3) * (1 - ease((age - dur + 0.3) / 0.3)); al = int(255 * a)
    lay = Image.new("RGBA", (W, H), (6, 8, 16, int(225 * a))); d = ImageDraw.Draw(lay); ph, bal = PHASE[chn]; RED = (255, 110, 90)
    prev = PHASE.get(chn - 1, (0, .5))[1]; bal = lerp(prev, bal, ease((age - 0.4) / 1.2))
    text_c(d, (W / 2, 80), "THE TITAN WAR", font(FS, 60), GOLD + (al,), stroke=2); text_c(d, (W / 2, 140), ph, font(FB, 32), (230, 220, 200, al))
    x0, x1, y = 260, W - 260, 205; m = lerp(x1, x0, bal)
    d.rounded_rectangle((x0, y - 16, x1, y + 16), 16, fill=(190, 50, 30, al)); d.rounded_rectangle((x0, y - 16, max(x0 + 34, m), y + 16), 16, fill=GOLD + (al,))
    d.polygon([(m - 16, y - 34), (m + 16, y - 34), (m, y - 12)], fill=(255, 255, 255, al))
    text_c(d, (505, 285), "MOUNT OLYMPUS", font(FS, 46), GOLD + (al,)); text_c(d, (W - 560, 285), "MOUNT OTHRYS", font(FS, 46), RED + (al,))
    d.line((W / 2, 260, W / 2, 1000), fill=(110, 100, 90, al), width=2)
    for k, (nm, c) in enumerate(LEFT):
        if c > chn: continue
        new = c == chn and chn > 4; b = ease((age - 0.5) / 0.4) if new else 1.0; col = k % 2; row = k // 2
        cx = 285 + col * 440; cy = 365 + row * 100; aa = int(al * b)
        d.rounded_rectangle((cx - 208, cy - 38, cx + 208, cy + 38), 12, fill=(70, 50, 10, aa) if new else (32, 28, 18, aa), outline=GOLD + (aa,) if new else (150, 120, 60, aa), width=4 if new else 2)
        text_c(d, (cx, cy), nm, font(FS, 32 if len(nm) < 14 else 28 if len(nm) < 21 else 23), (255, 230, 160, aa))
    for k, (nm, c) in enumerate(RIGHT):
        cx = W - 560; cy = 365 + k * 122; lost = chn >= 11
        d.rounded_rectangle((cx - 270, cy - 46, cx + 270, cy + 46), 12, fill=(34, 16, 16, al), outline=(110, 60, 55, al) if lost else RED + (al,), width=2)
        text_c(d, (cx, cy - (14 if lost else 0)), nm, font(FS, 34 if len(nm) < 14 else 28), (170, 130, 125, al) if lost else (255, 200, 190, al))
        if lost: text_c(d, (cx, cy + 22), FATE[chn][k], font(FB, 24), (255, 110, 90, int(al * ease((age - 0.5 - k * 0.12) / 0.3))))
    fr.alpha_composite(lay)
def draw_card(fr, c, age, dur):
    a = ease(age / 0.25) * (1 - ease((age - dur + 0.25) / 0.25))
    bg = cardbg(c["ch"]).copy(); bg.putalpha(int(255 * a)); fr.alpha_composite(bg)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); al = int(255 * a); sc = 1 + 0.06 * (1 - ease(age / 0.6)); last = c["ch"] == 15
    text_c(d, (W / 2, 330), "15 / 15  \u00b7  THE FINAL TWIST" if last else f"{c['ch']}  /  15", font(FB, int(44 * sc)), (255, 110, 90, al) if last else (220, 200, 160, al), stroke=3)
    d.line((W / 2 - 260, 390, W / 2 + 260, 390), fill=GOLD + (al,), width=3)
    nm = c["name"]; text_c(d, (W / 2, 520), nm, font(FS, int((150 if len(nm) < 11 else 120 if len(nm) < 14 else 104) * sc)), GOLD + (al,), stroke=5, sc=(40, 20, 0, al))
    d.line((W / 2 - 260, 640, W / 2 + 260, 640), fill=GOLD + (al,), width=3)
    txt = c["title"]; k = min(len(txt), int(len(txt) * clamp((age - 0.3) / 0.7))); text_c(d, (W / 2, 720), txt[:k], font(FB, 50), (255, 255, 255, al), stroke=3, sc=(0, 0, 0, al))
    fr.alpha_composite(lay)
_CB = {}
def cardbg(n):
    if n not in _CB:
        nm = CH_IMG[n]
        if nm[0] == "@":
            b = subprocess.run(["ffmpeg","-loglevel","error","-ss","2","-i",CLIPD+nm[1:]+".mp4","-frames:v","1","-vf",f"scale={W}:{H}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout; im = Image.frombytes("RGB",(W,H),b)
        else: im = shot_frame([nm,.5,.5,1.05,"cover",0.1,0],0)
        im = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(9))).enhance(0.45); _CB[n] = im.convert("RGBA")
    return _CB[n]
def board_on(n): return n in PHASE

# ---------- specials ----------
def draw_special(fr, t):
    for kind, li in SPECIAL.items():
        a0 = L[li]["start"]; a1 = L[li + 1]["start"] if li + 1 < len(L) else TOTAL
        if kind == "end": a1 = TOTAL
        if not (a0 - 0.1 <= t < a1): continue
        age = t - a0; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        if kind == "sub":
            for c in CH:
                pass
            if age < 0: continue
            a = ease(age / 0.4); y = H - 330 + int((1 - a) * 200)
            d.rounded_rectangle((W / 2 - 330, y, W / 2 + 330, y + 120), 60, fill=(204, 0, 0, int(240 * a)))
            text_c(d, (W / 2 + 30, y + 60), "SUBSCRIBE", font(FB, 60), (255, 255, 255, int(255 * a)))
            d.polygon([(W / 2 - 270, y + 32), (W / 2 - 270, y + 88), (W / 2 - 222, y + 60)], fill=(255, 255, 255, int(255 * a)))
            if age > 1.6:
                b = ease((age - 1.6) / 0.3); text_c(d, (W / 2, y - 60), "♥  LIKE  &  SUBSCRIBE", font(FB, 44), GOLD + (int(255 * b),), stroke=3)
        elif kind == "end":
            a = ease(age / 0.6); bg = cardbg(10).copy(); bg.putalpha(int(255 * a)); fr.alpha_composite(bg); al = int(255 * a)
            text_c(d, (W / 2, 150), "KEEP WATCHING", font(FB, 44), (230, 210, 170, al))
            d.rounded_rectangle((150, 260, 930, 700), 24, outline=GOLD + (al,), width=4, fill=(0, 0, 0, int(120 * a)))
            text_c(d, (540, 420), "EVERY GREEK GOD", font(FS, 54), GOLD + (al,), stroke=3); text_c(d, (540, 490), "BEFORE ZEUS", font(FS, 54), GOLD + (al,), stroke=3)
            d.rounded_rectangle((990, 260, 1770, 700), 24, outline=GOLD + (al,), width=4, fill=(0, 0, 0, int(120 * a)))
            text_c(d, (1380, 420), "12 OLYMPIANS.", font(FS, 54), GOLD + (al,), stroke=3); text_c(d, (1380, 490), "WHY 13?", font(FS, 54), GOLD + (al,), stroke=3)
            pulse = 1 + 0.04 * math.sin(age * 4)
            d.rounded_rectangle((W / 2 - 420 * pulse, 800, W / 2 + 420 * pulse, 920), 60, fill=(204, 0, 0, al))
            text_c(d, (W / 2, 860), "SUBSCRIBE FOR THE NEXT ONE", font(FB, 46), (255, 255, 255, al))
        fr.alpha_composite(lay)

def frame(fi):
    t = fi / FPS
    base, lab, a0 = base_frame(t); fr = base.convert("RGBA")
    fr.alpha_composite(vignette()); fr.alpha_composite(grain(fi // 2))
    special_on = any(L[li]["start"] - 0.1 <= t < (L[li + 1]["start"] if li + 1 < len(L) else TOTAL) for li in SPECIAL.values()) or t >= END_T
    for c in CH:
        e = c["card"] + (5.8 if board_on(c["ch"]) else 2.4)
        if c["card"] - 0.1 <= t < e: special_on = True
        elif e <= t < e + 5 and a0 < e: a0 = e
    if not special_on: lower_third(fr, lab, t - a0)
    draw_special(fr, t)
    for c in CH:
        if c["card"] - 0.1 <= t < c["card"] + 2.4: draw_card(fr, c, t - c["card"] + 0.1, 2.5)
        elif board_on(c["ch"]) and c["card"] + 2.4 <= t < c["card"] + 5.8: draw_board(fr, c["ch"], t - c["card"] - 2.4, 3.4)
    subtitle(fr, t)
    return fr.convert("RGB")

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "info":
        print("total", TOTAL, "shots", len(TL), "frames", int(TOTAL * FPS))
        for c in CH: print(c["ch"], c["name"], round(c["card"], 2))
    elif cmd == "still":
        frame(int(float(sys.argv[2]) * FPS)).save(sys.argv[3], quality=85)
    elif cmd == "render":
        f0, f1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for fi in range(f0, f1):
            p.stdin.write(frame(fi).tobytes())
            if fi % 900 == 0: print(out, fi, flush=True)
        p.stdin.close(); p.wait()
