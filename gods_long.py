# Twist Diaries long-form builder (16:9). Free: PIL frames piped to ffmpeg.
# usage: python3 gods_long.py render <f0> <f1> <out.mp4>   |  python3 gods_long.py still <t> <out.jpg>  |  python3 gods_long.py info
# Needs: timing.json (tts_long.py), shots.py (SHOTS per line, LABELS, TREE_HL, specials), img/*.jpg
import json, sys, math, random, subprocess, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from shots import SHOTS, SPECIAL, TREE_HL, CH_IMG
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

# ---------- timeline of shots ----------
def parse(s):
    p = s.split("|"); lab = p[1].strip() if len(p) > 1 else None; t = p[0].split()
    name = t[0]; mode = "fit" if name.startswith(("k_", "p_")) else "cover"
    fx = float(t[1]) if len(t) > 1 else 0.5; fy = float(t[2]) if len(t) > 2 else 0.5; z = float(t[3]) if len(t) > 3 else 1.05
    if mode == "fit" and len(t) > 3: z = 1.0
    return [name, fx, fy, z, mode, 0.12, 0.0], lab
TL = []  # (t0,t1,spec,label)
rnd = random.Random(5)
for i, ln in enumerate(L):
    a = ln["start"] - (0.06 if i else 0); b = L[i + 1]["start"] - 0.06 if i + 1 < len(L) else TOTAL
    ch = [c for c in CH if c["ch"] == ln["ch"]]
    if i > 0 and ch and L[i - 1]["ch"] != ln["ch"]: a = ch[0]["card"] - 0.15
    specs = SHOTS.get(i, ["carina"])
    n = max(len(specs), math.ceil((b - a) / 6.0))
    items = [parse(specs[k % len(specs)]) for k in range(n)]
    for k in range(n):
        sp, lab = items[k]; sp = list(sp)
        if k >= len(specs):  # extra crop variation
            sp[1] = clamp(sp[1] + rnd.uniform(-0.2, 0.2), 0.1, 0.9); sp[2] = clamp(sp[2] + rnd.uniform(-0.15, 0.15), 0.1, 0.9); sp[3] = sp[3] * 1.18; lab = None
        sp[5] = rnd.choice([0.10, 0.14, -0.08]); sp[6] = rnd.choice([0.0, 0.04, -0.04])
        TL.append((a + (b - a) * k / n, a + (b - a) * (k + 1) / n, sp, lab))
XF = 0.3
def base_frame(t):
    for j, (a, b, sp, lab) in enumerate(TL):
        if a <= t < b or j == len(TL) - 1:
            fr = shot_frame(sp, (t - a) / max(0.01, b - a + XF))
            if j > 0 and t - a < XF:
                pa, pb, psp, _ = TL[j - 1]
                fr = Image.blend(shot_frame(psp, (t - pa) / max(0.01, pb - pa + XF)), fr, ease((t - a) / XF))
            return fr, lab, a
    return Image.new("RGB", (W, H)), None, 0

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
NAMES = set("ZEUS CHAOS GAIA URANUS TARTARUS EROS EREBUS NYX PONTUS POSEIDON HESIOD OVID APOLLO DELPHI TYPHON KRONOS PHANES ORPHICS CUPID OCEANUS TETHYS HYPERION THEIA HELIOS SELENE EOS IAPETUS MENOETIUS ATLAS PROMETHEUS EPIMETHEUS THEMIS MNEMOSYNE COEUS PHOEBE CRIUS RHEA HERA HYPNOS THANATOS NEREUS THAUMAS PHORCYS ECHIDNA HOMER SATURN SATURDAY CHAOS OCEAN HYPNOSIS NEMESIS MUSIC TITANS".split())
def subtitle(fr, t):
    if t >= END_T - 0.1: return
    for ci, ch in enumerate(CHUNKS):
        if ch[0][0] - 0.05 <= t < ch[-1][1] + 0.05:
            s = sub_img(ci); fr.alpha_composite(s, ((W - s.width) // 2, H - 130)); return

def text_c(d, xy, txt, f, fill, stroke=0, sc=(0, 0, 0), anchor="mm"):
    d.text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sc)

def lower_third(fr, lab, age):
    if not lab or age > 4.0: return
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

# ---------- chapter card + family tree ----------
TREE = [["CHAOS", "GAIA", "TARTARUS", "EROS", "EREBUS", "NYX", "URANUS", "PONTUS"],
        ["OCEANUS", "TETHYS", "HYPERION", "THEIA", "COEUS", "PHOEBE", "CRIUS", "IAPETUS", "THEMIS", "MNEMOSYNE", "RHEA", "KRONOS"],
        ["HESTIA", "DEMETER", "HERA", "HADES", "POSEIDON", "ZEUS"]]
ROWT = ["THE PRIMORDIAL GODS", "THE TWELVE TITANS", "THE OLYMPIANS"]
def node_xy(r, k):
    n = len(TREE[r]); y = [300, 600, 890][r]; span = [1560, 1690, 1100][r]
    return W / 2 - span / 2 + span * k / (n - 1), y
def draw_tree(fr, chn, age, dur):
    a = ease(age / 0.3) * (1 - ease((age - dur + 0.3) / 0.3))
    lay = Image.new("RGBA", (W, H), (6, 8, 16, int(235 * a))); d = ImageDraw.Draw(lay)
    hl = TREE_HL.get(chn, set()); seen = set().union(*[TREE_HL[c] for c in TREE_HL if c < chn]) if chn > 1 else set()
    al = int(255 * a)
    for r in range(3):
        text_c(d, (W / 2, [215, 515, 805][r]), ROWT[r], font(FB, 26), (170, 150, 110, al))
    # links
    gx, gy = node_xy(0, 1); ux, uy = node_xy(0, 6)
    mx = (gx + ux) / 2
    d.line((gx, gy + 30, gx, gy + 70, ux, gy + 70, ux, uy + 30), fill=(120, 100, 70, al), width=3)
    d.line((mx, gy + 70, mx, 560), fill=(120, 100, 70, al), width=3)
    x0, _ = node_xy(1, 0); x1, _ = node_xy(1, 11); d.line((x0, 560, x1, 560), fill=(120, 100, 70, al), width=3)
    rx, ry = node_xy(1, 10); kx, ky = node_xy(1, 11)
    d.line((rx, ry + 30, rx, ry + 60, kx, ry + 60, kx, ry + 30), fill=(120, 100, 70, al), width=3)
    o0, _ = node_xy(2, 0); o5, _ = node_xy(2, 5); d.line(((rx + kx) / 2, ry + 60, (rx + kx) / 2, 850), fill=(120, 100, 70, al), width=3)
    d.line((o0, 850, o5, 850), fill=(120, 100, 70, al), width=3)
    pulse = 0.5 + 0.5 * math.sin(age * 5)
    for r in range(3):
        for k, nm in enumerate(TREE[r]):
            x, y = node_xy(r, k)
            if r == 1: d.line((x, 560, x, y - 26), fill=(120, 100, 70, al), width=2)
            if r == 2: d.line((x, 850, x, y - 26), fill=(120, 100, 70, al), width=2)
            f = font(FS, 30 if r == 0 else (17 if nm == "MNEMOSYNE" else 19) if r == 1 else 28)
            tw = f.getlength(nm); pd = 8 if r == 1 else 14; bx = (x - tw / 2 - pd, y - 24, x + tw / 2 + pd, y + 24)
            if nm in hl:
                for g in range(5, 0, -1):
                    d.rounded_rectangle((bx[0] - g * 4, bx[1] - g * 4, bx[2] + g * 4, bx[3] + g * 4), 16, fill=(255, 190, 60, int(al * 0.05 * pulse)))
                d.rounded_rectangle(bx, 10, fill=(60, 42, 10, al), outline=GOLD + (al,), width=3); col = (255, 225, 140, al)
            elif nm in seen: d.rounded_rectangle(bx, 10, fill=(30, 26, 18, al), outline=(150, 120, 60, al), width=2); col = (210, 180, 120, al)
            elif r == 2 and chn < 12: d.rounded_rectangle(bx, 10, fill=(18, 18, 24, al), outline=(60, 60, 70, al), width=2); col = (90, 90, 100, al); nm = "?" * len(nm)
            else: d.rounded_rectangle(bx, 10, fill=(18, 18, 24, al), outline=(70, 70, 80, al), width=2); col = (150, 150, 160, al)
            text_c(d, (x, y), nm, f, col)
    fr.alpha_composite(lay)
def draw_card(fr, c, age, dur):
    a = ease(age / 0.25) * (1 - ease((age - dur + 0.25) / 0.25))
    bg = blurbg(CH_IMG[c["ch"]]).convert("RGBA"); bg.putalpha(int(255 * a)); fr.alpha_composite(bg)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); al = int(255 * a)
    sc = 1 + 0.06 * (1 - ease(age / 0.6))
    text_c(d, (W / 2, 330), f"{c['ch']}  /  12", font(FB, int(44 * sc)), (220, 200, 160, al))
    d.line((W / 2 - 260, 390, W / 2 + 260, 390), fill=GOLD + (al,), width=3)
    nm = c["name"]; f = font(FS, int((150 if len(nm) < 12 else 104) * sc))
    text_c(d, (W / 2, 520), nm, f, GOLD + (al,), stroke=4, sc=(40, 20, 0, al))
    d.line((W / 2 - 260, 640, W / 2 + 260, 640), fill=GOLD + (al,), width=3)
    tf = font(FB, 52); txt = c["title"]; k = min(len(txt), int(len(txt) * clamp((age - 0.3) / 0.7)))
    text_c(d, (W / 2, 720), txt[:k], tf, (255, 255, 255, al), stroke=3, sc=(0, 0, 0, al))
    fr.alpha_composite(lay)

# ---------- specials ----------
def draw_special(fr, t):
    for kind, li in SPECIAL.items():
        a0 = L[li]["start"]; a1 = L[li + 1]["start"] if li + 1 < len(L) else TOTAL
        if kind == "end": a1 = TOTAL
        if not (a0 - 0.1 <= t < a1): continue
        age = t - a0; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        if kind == "sub":
            a = ease(age / 0.4); y = H - 330 + int((1 - a) * 200)
            d.rounded_rectangle((W / 2 - 330, y, W / 2 + 330, y + 120), 60, fill=(204, 0, 0, int(240 * a)))
            text_c(d, (W / 2 + 30, y + 60), "SUBSCRIBE", font(FB, 60), (255, 255, 255, int(255 * a)))
            d.polygon([(W / 2 - 270, y + 32), (W / 2 - 270, y + 88), (W / 2 - 222, y + 60)], fill=(255, 255, 255, int(255 * a)))
            if age > 1.6:
                b = ease((age - 1.6) / 0.3); text_c(d, (W / 2, y - 60), "♥  LIKE  &  SUBSCRIBE", font(FB, 44), GOLD + (int(255 * b),), stroke=3)
        elif kind == "saturday":
            dim = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * ease(age / 0.4)))); fr.alpha_composite(dim)
            ts = wtime(li, "Saturday"); tsd = wtime(li, "Saturns")
            f = font(FS, 150)
            if t < ts: text_c(d, (W / 2, H / 2 - 40), "KRONOS = SATURN", font(FS, 110), GOLD, stroke=4)
            elif t < tsd: text_c(d, (W / 2, H / 2 - 40), "SATURDAY", f, GOLD, stroke=5)
            else:
                text_c(d, (W / 2, H / 2 - 110), "SATURDAY", f, GOLD, stroke=5)
                text_c(d, (W / 2, H / 2 + 60), "= SATURN'S DAY", font(FS, 84), WHITE, stroke=4)
        elif kind == "words":
            dim = Image.new("RGBA", (W, H), (0, 0, 0, int(190 * ease(age / 0.4)))); fr.alpha_composite(dim)
            items = [("CHAOS", "Chaos"), ("OCEAN", "Oceanus"), ("ATLAS", "Atlas"), ("HYPNOSIS", "Hypnos"), ("NEMESIS", "Nemesis"), ("MUSIC", "the Muses"), ("SATURDAY", "Saturn")]
            keys = ["Chaos", "Ocean", "Atlas", "Hypnosis", "Nemesis", "Music", "Saturday"]
            for k, ((wd, src), key) in enumerate(zip(items, keys)):
                tk = wtime(li, key)
                if t < tk - 0.05: continue
                b = ease((t - tk) / 0.25); col, row = k % 4, k // 4
                x = W / 2 + (col - 1.5) * 430 if row == 0 else W / 2 + (col - 1) * 430; y = 380 + row * 260
                text_c(d, (x, y - int((1 - b) * 30)), wd, font(FS, 70), GOLD + (int(255 * b),), stroke=3)
                text_c(d, (x, y + 62), "from " + src, font(FR, 30), (230, 230, 230, int(255 * b)))
        elif kind == "end":
            a = ease(age / 0.6); bg = blurbg("carina").convert("RGBA"); bg.putalpha(int(255 * a)); fr.alpha_composite(bg)
            al = int(255 * a)
            text_c(d, (W / 2, 150), "NEXT ON TWIST DIARIES", font(FB, 40), (220, 200, 160, al))
            d.rounded_rectangle((150, 260, 930, 700), 24, outline=GOLD + (al,), width=4, fill=(0, 0, 0, int(120 * a)))
            text_c(d, (540, 420), "THE 12 OLYMPIANS", font(FS, 62), GOLD + (al,), stroke=3)
            text_c(d, (540, 520), "So why are there 13?", font(FB, 46), (255, 255, 255, al))
            d.rounded_rectangle((990, 260, 1770, 700), 24, outline=(200, 200, 200, al), width=3, fill=(0, 0, 0, int(120 * a)))
            text_c(d, (1380, 420), "WATCH NEXT", font(FB, 52), (255, 255, 255, al))
            text_c(d, (1380, 500), "a Twist Diaries Short", font(FR, 34), (220, 220, 220, al))
            pulse = 1 + 0.04 * math.sin(age * 4)
            d.rounded_rectangle((W / 2 - 420 * pulse, 800, W / 2 + 420 * pulse, 920), 60, fill=(204, 0, 0, al))
            text_c(d, (W / 2, 860), "SUBSCRIBE FOR THE NEXT ONE", font(FB, 46), (255, 255, 255, al))
        fr.alpha_composite(lay)

def frame(fi):
    t = fi / FPS
    base, lab, a0 = base_frame(t); fr = base.convert("RGBA")
    fr.alpha_composite(vignette()); fr.alpha_composite(grain(fi // 2))
    special_on = any(L[li]["start"] - 0.1 <= t < (L[li + 1]["start"] if li + 1 < len(L) else TOTAL) for li in SPECIAL.values()) or t >= END_T
    if not special_on: lower_third(fr, lab, t - a0)
    draw_special(fr, t)
    for c in CH:
        if c["card"] - 0.1 <= t < c["card"] + 2.4: draw_card(fr, c, t - c["card"] + 0.1, 2.5)
        elif c["card"] + 2.4 <= t < c["card"] + 5.6: draw_tree(fr, c["ch"], t - c["card"] - 2.4, 3.2)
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
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for fi in range(f0, f1):
            p.stdin.write(frame(fi).tobytes())
            if fi % 900 == 0: print(out, fi, flush=True)
        p.stdin.close(); p.wait()
