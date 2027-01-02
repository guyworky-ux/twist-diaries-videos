"""In this town, everyone shrinks when they lie - blocky cartoon renderer. python3 town.py narration.mp3 words.json out.mp4"""
import sys, json, subprocess, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
NAR, WJ, OUT = sys.argv[1:4]
W, H, FPS, SR = 1080, 1920, 30, 48000
A = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
words = [(a, b, t.strip()) for a, b, t in json.load(open(WJ))]
END = 25.6
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def F(s): return ImageFont.truetype(A, int(s))

# ---------- characters ----------
def char(d, x, yf, s, c, mouth=0.0, hair=None, hat=None, glasses=False, coat=None, blink=False, squash=1.0, arm=0.0):
    """blocky character, feet at (x,yf), scale s (1 = 620 px tall)"""
    if s <= 0.01: return
    k = s; ol = max(1, int(6 * k))
    sy = squash; sx = 1 / squash
    def R(x0, y0, x1, y1, fill, r=10):
        d.rounded_rectangle([x + x0 * k * sx, yf - y1 * k * sy, x + x1 * k * sx, yf - y0 * k * sy], radius=max(1, int(r * k)), fill=fill, outline="black", width=ol)
    pants, shirt, skin = c
    R(-80, 0, -8, 210, pants); R(8, 0, 80, 210, pants)                 # legs
    R(-95, 200, 95, 420, coat or shirt)                                # torso
    a = arm * 60
    R(-165, 230 + a, -92, 410 + a * 0.2, coat or shirt); R(92, 230, 165, 410, coat or shirt)  # arms
    R(-165, 200 + a, -92, 240 + a, skin, 8); R(92, 200, 165, 240, skin, 8)                   # hands
    R(-80, 425, 80, 600, skin, 22)                                     # head
    if hair: R(-86, 560, 86, 625, hair, 18)
    if hat: R(-100, 590, 100, 615, hat, 6); R(-70, 610, 70, 690, hat, 8)
    ey = yf - 530 * k * sy
    for ex in (-38, 38):
        X = x + ex * k * sx
        if blink: d.line([X - 14 * k, ey, X + 14 * k, ey], fill="black", width=max(1, int(6 * k)))
        else: d.ellipse([X - 13 * k, ey - 17 * k, X + 13 * k, ey + 17 * k], fill="black")
    if glasses:
        for ex in (-38, 38):
            X = x + ex * k * sx; d.ellipse([X - 30 * k, ey - 28 * k, X + 30 * k, ey + 28 * k], outline="black", width=max(1, int(5 * k)))
    my = yf - 470 * k * sy; mw = 34 * k; mh = max(3 * k, mouth * 30 * k)
    if mouth > 0.05: d.ellipse([x - mw * 0.7, my - mh, x + mw * 0.7, my + mh], fill=(90, 20, 20), outline="black", width=max(1, int(4 * k)))
    else: d.arc([x - mw, my - 25 * k, x + mw, my + 12 * k], 20, 160, fill="black", width=max(1, int(6 * k)))

def bubble(d, x, y, text, s=1.0):
    f = F(70 * s); lines = text.split("\n")
    w = max(f.getlength(l) for l in lines) + 70 * s; h = len(lines) * 84 * s + 50 * s
    d.rounded_rectangle([x - w / 2, y - h, x + w / 2, y], radius=int(40 * s), fill="white", outline="black", width=7)
    d.polygon([(x - 30, y - 4), (x + 30, y - 4), (x + 50, y + 60)], fill="white", outline="black")
    d.line([(x - 26, y - 3), (x + 26, y - 3)], fill="white", width=9)
    for i, l in enumerate(lines): d.text((x, y - h + 25 * s + i * 84 * s), l, font=f, fill="black", anchor="ma")

def poof(d, x, y, t, s=1.0):
    if not 0 <= t < 0.6: return
    r = 40 + 260 * t; a = int(255 * (1 - t / 0.6))
    for i in range(8):
        ang = i * math.pi / 4; px = x + math.cos(ang) * r * s; py = y - 150 * s + math.sin(ang) * r * 0.6 * s
        rr = (40 - 40 * t) * s + 6
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(255, 255, 255, a), outline=(0, 0, 0, a), width=4)

# ---------- backgrounds ----------
def room(d, wall, floor, y=1320):
    d.rectangle([0, 0, W, y], fill=wall); d.rectangle([0, y, W, H], fill=floor); d.line([0, y, W, y], fill="black", width=8)
def town(d, y=1320):
    for i in range(y): pass
    d.rectangle([0, 0, W, y], fill=(120, 200, 255)); d.rectangle([0, y, W, H], fill=(110, 190, 90))
    d.rectangle([0, y + 80, W, y + 260], fill=(150, 150, 160)); d.line([0, y, W, y], fill="black", width=8)
    for hx, hw, hh, col in [(-40, 300, 520, (240, 120, 100)), (290, 260, 640, (250, 210, 110)), (580, 280, 480, (140, 180, 240)), (880, 260, 600, (200, 140, 220))]:
        d.rectangle([hx, y - hh, hx + hw, y], fill=col, outline="black", width=7)
        d.polygon([(hx - 20, y - hh), (hx + hw / 2, y - hh - 160), (hx + hw + 20, y - hh)], fill=(170, 60, 50), outline="black")
        for wy in range(y - hh + 60, y - 120, 170):
            d.rectangle([hx + 40, wy, hx + 110, wy + 90], fill=(255, 250, 200), outline="black", width=5)
            d.rectangle([hx + hw - 110, wy, hx + hw - 40, wy + 90], fill=(255, 250, 200), outline="black", width=5)
    d.ellipse([820, 120, 1000, 300], fill=(255, 230, 80), outline="black", width=6)

def chair(d, x, y, s=1.0):
    d.rectangle([x - 100 * s, y - 250 * s, x + 100 * s, y - 220 * s], fill=(160, 100, 50), outline="black", width=6)
    d.rectangle([x + 70 * s, y - 520 * s, x + 100 * s, y - 220 * s], fill=(160, 100, 50), outline="black", width=6)
    for lx in (-95, 65): d.rectangle([x + lx * s, y - 220 * s, x + (lx + 30) * s, y], fill=(130, 80, 40), outline="black", width=6)
def board(d, text):
    d.rectangle([140, 380, 940, 820], fill=(40, 100, 60), outline=(120, 70, 30), width=22)
    d.text((540, 600), text, font=F(80), fill="white", anchor="mm")
def toothbrush(d, x, y, s=1.0):
    d.rounded_rectangle([x - 18 * s, y - 330 * s, x + 18 * s, y], radius=int(14 * s), fill=(80, 170, 255), outline="black", width=5)
    d.rectangle([x - 26 * s, y - 420 * s, x + 26 * s, y - 330 * s], fill="white", outline="black", width=5)
def syringe(d, x, y, s=1.0):
    d.rectangle([x, y - 30 * s, x + 170 * s, y + 30 * s], fill=(220, 240, 255), outline="black", width=5)
    d.line([x + 170 * s, y, x + 250 * s, y], fill="black", width=6)
def hamster(d, x, y, s=1.0):
    d.ellipse([x - 170 * s, y - 190 * s, x + 170 * s, y], fill=(210, 150, 80), outline="black", width=7)
    d.ellipse([x + 100 * s, y - 210 * s, x + 150 * s, y - 160 * s], fill=(230, 170, 110), outline="black", width=5)
    d.ellipse([x + 120 * s, y - 120 * s, x + 140 * s, y - 100 * s], fill="black")
    d.ellipse([x + 158 * s, y - 95 * s, x + 178 * s, y - 80 * s], fill=(240, 120, 140))
def anthill(d, x, y, s=1.0):
    d.chord([x - 330 * s, y - 330 * s, x + 330 * s, y + 330 * s], 180, 360, fill=(170, 120, 70), outline="black", width=8)
    d.ellipse([x - 40 * s, y - 330 * s, x + 40 * s, y - 300 * s], fill=(60, 40, 20))
    for ax, ay in [(-220, -40), (-120, -150), (140, -120), (240, -30), (30, -220)]:
        d.ellipse([x + ax * s - 14, y + ay * s - 9, x + ax * s + 14, y + ay * s + 9], fill="black")
def podium(d, x, y):
    d.rectangle([x - 170, y - 330, x + 170, y], fill=(120, 60, 160), outline="black", width=8)
    d.text((x, y - 170), "MAYOR", font=F(64), fill="white", anchor="mm")

SK = [(255, 214, 170), (200, 140, 100), (140, 90, 60), (250, 200, 160)]
TEACH = ((60, 60, 90), (200, 80, 80), SK[0]); DENT = ((70, 70, 90), (230, 240, 255), SK[1])
MOM = ((60, 90, 160), (240, 120, 170), SK[3]); FRIEND = ((50, 50, 60), (90, 200, 120), SK[2])
MAYOR = ((40, 40, 50), (40, 40, 60), SK[0]); ME = ((40, 80, 200), (250, 200, 40), SK[1])

def talk(t, a, b):  # mouth open while speaking
    return 0.9 * abs(math.sin(t * 17)) if a <= t < b else 0.0
def shrink(t, t0, target, dur=0.45):
    x = ease((t - t0) / dur); s = lerp(1, target, x)
    sq = 1 + 0.25 * math.sin(min(max((t - t0) / dur, 0), 1) * math.pi)
    return s, sq
def wt(word_i): return words[word_i][0]

# ---------- scenes ----------
def scene(t):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im, "RGBA"); zoom = (1.35, 540, 1430)
    if t < 2.7:   # intro: town, one guy shrinks on "lie"
        town(d)
        for i, (x, c) in enumerate([(200, TEACH), (420, FRIEND), (660, MOM), (880, DENT)]):
            bob = 8 * math.sin(t * 6 + i)
            s = 0.62
            if i == 2:
                s, sq = shrink(t, 1.75, 0.15); char(d, x, 1560 + bob, 0.62 * s, c, squash=sq, mouth=talk(t, 0.9, 1.7)); poof(d, x, 1560, t - 1.75, 0.62)
                if 0.9 <= t < 1.75: bubble(d, x, 1120, "I'M 25", 0.8)
            else: char(d, x, 1560 + bob, s, c, blink=(int(t * 3 + i) % 7 == 0))
    elif t < 5.6:  # teacher
        room(d, (250, 235, 200), (190, 150, 110)); board(d, "HOMEWORK\nIS FUN :)".replace("\n", "  ")); chair(d, 800, 1700)
        s, sq = shrink(t, 4.2, 0.42)
        char(d, 400, 1700, 0.95 * s, TEACH, mouth=talk(t, 2.75, 3.9), glasses=True, hair=(120, 120, 120), squash=sq, arm=0.4 if t < 4 else 0)
        poof(d, 400, 1700, t - 4.2, 0.95)
        if 2.75 <= t < 4.2: bubble(d, 420, 1000, "HOMEWORK\nIS FUN!")
        if t > 4.6: zoom = (lerp(1.35, 1.9, ease((t - 4.6) / 0.6)), 600, lerp(1430, 1600, ease((t - 4.6) / 0.6)))
    elif t < 8.6:  # dentist
        room(d, (200, 235, 240), (230, 230, 235)); d.rectangle([620, 1250, 1060, 1340], fill=(250, 250, 250), outline="black", width=7)
        toothbrush(d, 880, 1255, 0.9)
        s, sq = shrink(t, 7.1, 0.1)
        if t < 7.6: char(d, 380, 1700, 0.95 * s, DENT, mouth=talk(t, 5.65, 6.9), coat=(250, 250, 255), hair=(60, 40, 30), squash=sq)
        else: char(d, 760, 1255, 0.07, DENT, coat=(250, 250, 255), hair=(60, 40, 30), mouth=0.6 * abs(math.sin(t * 20)))
        poof(d, 380, 1700, t - 7.1, 0.95)
        if 5.65 <= t < 7.1: bubble(d, 400, 1000, "THIS WON'T\nHURT A BIT")
        if t >= 7.6: zoom = (3.4, 800, 1180)
    elif t < 11.45:  # mom
        room(d, (255, 225, 230), (170, 120, 90))
        if t < 10.5:
            s, sq = shrink(t, 10.15, 0.12)
            char(d, 330, 1700, 0.95 * s, MOM, mouth=talk(t, 8.7, 9.8), hair=(110, 60, 30), squash=sq)
            if s > 0.5: syringe(d, 420, 1380, s)
            char(d, 800, 1700, 0.62, ME, hair=(30, 20, 10), mouth=0.5 if t > 9.6 else 0)
            poof(d, 330, 1700, t - 10.15, 0.95)
            if 8.7 <= t < 10.15: bubble(d, 360, 1000, "THE SHOT\nWON'T HURT")
        else:
            char(d, 540, 1900, 1.55, ME, hair=(30, 20, 10))
            # pocket with tiny mom
            char(d, 480, 1185 + 10 * math.sin(t * 8), 0.2, MOM, hair=(110, 60, 30), mouth=0.6 * abs(math.sin(t * 18)))
            d.rectangle([400, 1165, 560, 1290], fill=(225, 175, 30), outline="black", width=8)
    elif t < 15.15:  # friend
        town(d)
        if t < 14.0:
            s, sq = shrink(t, 13.45, 0.12)
            char(d, 330, 1700, 0.9 * s, FRIEND, mouth=talk(t, 11.55, 12.8), hair=(40, 30, 20), squash=sq)
            char(d, 780, 1700, 0.8, ME, hair=(255, 60, 160))   # terrible pink haircut
            d.polygon([(700, 1700 - 0.8 * 625), (730, 1700 - 0.8 * 760), (760, 1700 - 0.8 * 625), (800, 1700 - 0.8 * 780), (840, 1700 - 0.8 * 625), (870, 1700 - 0.8 * 740)], fill=(255, 60, 160), outline="black")
            poof(d, 330, 1700, t - 13.45, 0.9)
            if 11.55 <= t < 13.45: bubble(d, 380, 1000, "I LOVE YOUR\nHAIRCUT")
        else:
            hx = lerp(-200, 700, (t - 14.0) / 1.15)
            hamster(d, hx, 1700 + 10 * abs(math.sin(t * 14)), 0.8)
            char(d, hx - 10, 1560 + 10 * abs(math.sin(t * 14)), 0.14, FRIEND, hair=(40, 30, 20), arm=1)
            zoom = (2.2, hx, 1560)
    elif t < 18.6:  # mayor
        town(d)
        for i, x in enumerate([120, 960]): char(d, x, 1860, 0.5, [FRIEND, TEACH][i])
        if t < 17.6:
            s, sq = shrink(t, 17.15, 0.05)
            char(d, 540, 1500, 0.8 * s, MAYOR, mouth=talk(t, 15.25, 16.9), hat=(30, 30, 30), squash=sq, arm=0.8)
            podium(d, 540, 1700); poof(d, 540, 1450, t - 17.15, 0.8)
            if 15.25 <= t < 17.15: bubble(d, 540, 800, "FREE PIZZA\nFOR EVERYONE!")
        else:
            anthill(d, 540, 1700, 1.0)
            char(d, 600, 1370 + 6 * math.sin(t * 9), 0.05, MAYOR, hat=(30, 30, 30))
            zoom = (lerp(1.35, 2.6, ease((t - 17.6) / 0.6)), 590, lerp(1430, 1400, ease((t - 17.6) / 0.6)))
    elif t < 20.3:  # everyone tiny
        town(d)
        for i, (x, c) in enumerate([(150, TEACH), (300, DENT), (450, MOM), (620, FRIEND), (780, MAYOR), (930, TEACH)]):
            char(d, x, 1600 + 5 * math.sin(t * 7 + i), 0.09, c, mouth=0.5 * abs(math.sin(t * 15 + i)))
        zoom = (2.8, 540, 1590)
    else:  # me
        town(d)
        s, sq = shrink(t, 22.05, 0.1, 0.5)
        char(d, 540, 1750, 1.15 * s, ME, hair=(30, 20, 10), mouth=talk(t, 20.35, 21.9), squash=sq, arm=0.5 if t < 22 else 0)
        for i, (x, c) in enumerate([(160, TEACH), (280, MOM), (820, FRIEND), (940, DENT)]):
            char(d, x, 1760, 0.09, c)
        poof(d, 540, 1750, t - 22.05, 1.15)
        if t > 22.6: zoom = (lerp(1.35, 3.2, ease((t - 22.6) / 0.6)), 540, lerp(1430, 1720, ease((t - 22.6) / 0.6)))
    return im, zoom

# captions: words grouped by 2-3
groups = []; cur = []
for a, b, w in words:
    cur.append((a, b, w))
    if len(cur) == 3 or w.endswith((".", ",", "!", "?")): groups.append(cur); cur = []
if cur: groups.append(cur)
def caption(t):
    for g in groups:
        if g[0][0] <= t < (g[-1][1] + 0.15):
            return " ".join(w for _, _, w in g).upper().replace("HUS.", "HUSS.")
    return None

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "v_.mp4"], stdin=subprocess.PIPE)
prev = None
for n in range(int(END * FPS)):
    t = n / FPS
    im, (z, cx, cy) = scene(t)
    f = np.asarray(im.convert("RGB"))
    if z != 1.0:
        M = np.float32([[z, 0, W / 2 - cx * z], [0, z, H * 0.55 - cy * z]])
        M[0, 2] = min(0, max(W - W * z, M[0, 2])); M[1, 2] = min(0, max(H - H * z, M[1, 2]))
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR)
    c = caption(t)
    if c:
        ci = Image.fromarray(f); dc = ImageDraw.Draw(ci); fz = 110
        while F(fz).getlength(c) > 980: fz -= 4
        dc.text((W / 2, 1730), c, font=F(fz), fill="white", stroke_width=11, stroke_fill="black", anchor="mm"); f = np.asarray(ci)
    enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait()

# audio: narration + soft shrink "bwoop" on every shrink
nar = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", NAR, "-af", "loudnorm=I=-15:TP=-1.5", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
a = np.zeros(int(END * SR), np.float32); a[:len(nar)] += nar[:len(a)]
def bwoop(t0, vol=0.22):
    d = 0.42; tt = np.arange(int(d * SR)) / SR; fr = 900 * np.exp(-tt * 5) + 180
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 4) * vol
    i = int(t0 * SR); k = min(len(x), len(a) - i); a[i:i + k] += x[:k]
for t0 in [1.75, 4.2, 7.1, 10.15, 13.45, 17.15, 22.05]: bwoop(t0)
(np.clip(a, -0.98, 0.98) * 32767).astype(np.int16).tofile("a_.raw")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "v_.mp4", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "a_.raw", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-movflags", "+faststart", OUT], check=True)
