#!/usr/bin/env python3
"""FiveDownRanks streamer-clip Short renderer (2026-12-21 rebuild).
usage: streamer_rank.py spec.json out.mp4
spec: {title:[line1,line2], red:"WORD", list:[{n:"#3",name:..,views:..}], list_y:1180,
       end:{q:"..", cta:"FOLLOW FOR PART 2", dur:1.5, bg_from:seg_index},
       segs:[{src, ss, to, cx(center x px in source), cw(crop width px, default 960*h/1080),
              reveal:k (list rows revealed), ctx:"context line", rank:"#3" (big rank flash at start),
              caps:[[t0,t1,"text","y|a"]] (times relative to segment; style y=yellow quote, a=*ACTION* meme),
              zoom:[[t0,t1,1.15]], bw:[t0,t1], freeze:{at:src_t, dur:s} (hold a still, audio continues),
              bleep:[[src_t0,src_t1]], flash:true}]}
Effects (ideas from the 2026-12-21 reference Short, made by us): punch-in zoom on reactions,
*ACTION* meme captions, black & white freeze on the payoff, white flash on cuts, rank stamp.
"""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
TMP = os.environ.get("FDR_TMP", "/tmp/fdr_render")
os.makedirs(TMP, exist_ok=True)


def font(s):
    return ImageFont.truetype(ANTON, s)


def text_c(d, xy, txt, f, fill, stroke=8, anchor="mm"):
    d.text(xy, txt, font=f, fill=fill, stroke_width=stroke, stroke_fill="black", anchor=anchor)


def fit(txt, size, maxw):
    while size > 20 and font(size).getlength(txt) > maxw:
        size -= 2
    return font(size)


def title_layer(spec, reveal, ctx):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    red = spec.get("red", "")
    y = 140
    for line in spec["title"]:
        f = fit(line, 104, W - 80)
        # draw word by word so the red word is red
        words = line.split(" ")
        total = f.getlength(line)
        x = (W - total) / 2
        for i, w in enumerate(words):
            col = (235, 30, 30) if w.strip("!?.,").upper() == red.upper() else "white"
            d.text((x, y), w, font=f, fill=col, stroke_width=8, stroke_fill="black", anchor="lm")
            x += f.getlength(w + " ")
        y += 118
    # side list
    ly = spec.get("list_y", 1180)
    fl, fv = font(46), font(34)
    for i, row in enumerate(spec.get("list", [])):
        yy = ly + i * 92
        shown = (i < reveal) if spec.get("reveal_top") else (i >= len(spec["list"]) - reveal)
        d.text((26, yy), row["n"], font=fl, fill=(255, 215, 0), stroke_width=5, stroke_fill="black", anchor="lm")
        nx = max(96, int(26 + fl.getlength(row["n"]) + 18))
        if shown:
            d.text((nx, yy - (6 if row.get("views") else 0)), row["name"], font=fl, fill=tuple(row["col"]) if row.get("col") else "white", stroke_width=5, stroke_fill="black", anchor="lm")
            if row.get("views"):
                d.text((nx + 2, yy + 34), row["views"], font=fv, fill=(255, 215, 0), stroke_width=4, stroke_fill="black", anchor="lm")
        else:
            d.text((nx, yy), "???", font=fl, fill=(200, 200, 200), stroke_width=5, stroke_fill="black", anchor="lm")
    if ctx:
        f = fit(ctx, 54, W - 60)
        text_c(d, (W / 2, 1640), ctx, f, "white", 6)
    return im


def cap_layer(txt, style):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if style == "a":   # *ACTION* meme caption, centre of the clip
        t = "*" + txt.upper() + "*"
        f = fit(t, 110, W - 80)
        text_c(d, (W / 2, 1000), t, f, (255, 230, 0), 10)
    elif style == "r":  # rank stamp
        f = font(230)
        text_c(d, (W / 2, 900), txt, f, (255, 215, 0), 14)
    elif style == "w":  # word-pop caption (house style from R1-R3), 1-3 words
        f = fit(txt.upper(), 96, W - 120)
        text_c(d, (W / 2, 1400), txt.upper(), f, (255, 230, 0), 10)
    else:              # quote caption, yellow at y=1440
        lines = wrap(txt, 66, W - 100)
        y = 1440 - (len(lines) - 1) * 40
        for ln in lines:
            text_c(d, (W / 2, y), ln, font(66), (255, 230, 0), 7)
            y += 80
    return im


def wrap(txt, size, maxw):
    f = font(size); out = []; cur = ""
    for w in txt.split():
        t = (cur + " " + w).strip()
        if f.getlength(t) > maxw and cur:
            out.append(cur); cur = w
        else:
            cur = t
    out.append(cur)
    return out


def end_layer(spec):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 150))
    d = ImageDraw.Draw(im)
    e = spec["end"]
    y = 820
    for ln in wrap(e["q"], 92, W - 100):
        text_c(d, (W / 2, y), ln, font(92), "white", 9); y += 110
    text_c(d, (W / 2, y + 90), e.get("cta", "FOLLOW FOR PART 2"), fit(e.get("cta", "FOLLOW FOR PART 2"), 100, W - 80), (255, 215, 0), 10)
    return im


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(cmd)); print(r.stderr[-3000:]); sys.exit(1)


def seg_video(i, s, spec):
    src, ss, to = s["src"], float(s["ss"]), float(s["to"])
    dur = to - ss
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")
    sw, sh = int(probe[0]), int(probe[1])
    cw = int(s.get("cw", round(sh * 960 / 1080)))
    cw = min(cw, sw)
    cx = s.get("cx", sw / 2)
    x0 = int(max(0, min(sw - cw, cx - cw / 2)))
    fh = int(round(W * sh / cw / 2) * 2)
    fh = min(fh, 1216)
    fy = 350 + (1216 - fh) // 2
    # zoom expression (punch-in, relative segment time t)
    zexp = "1"
    for z0, z1, zf in s.get("zoom", []):
        ramp = f"min(1,max(0,(t-{z0})/0.12))"
        zexp += f"+({zf}-1)*{ramp}*lt(t,{z1})"
    layers = []
    base = title_layer(spec, s.get("reveal", 0), s.get("ctx", ""))
    bp = f"{TMP}/s{i}_base.png"; base.save(bp); layers.append((bp, 0, dur))
    for c in s.get("caps", []):
        p = f"{TMP}/s{i}_c{len(layers)}.png"; cap_layer(c[2], c[3] if len(c) > 3 else "y").save(p)
        layers.append((p, c[0], c[1]))
    if s.get("rank"):
        p = f"{TMP}/s{i}_rank.png"; cap_layer(s["rank"], "r").save(p); layers.append((p, 0, 0.7))
    inp = []
    fr = s.get("freeze")
    if fr:
        inp += ["-ss", str(fr["at"]), "-i", src]  # video still source
    else:
        inp += ["-ss", str(ss), "-t", str(dur), "-i", src]
    inp += ["-ss", str(ss), "-t", str(dur), "-i", src]  # audio
    for p, _, _ in layers:
        inp += ["-loop", "1", "-t", str(dur), "-i", p]
    bw = s.get("bw")
    vsrc = "[0:v]"
    pre = f"{vsrc}trim=end_frame=1,loop=loop=-1:size=1,trim=duration={dur},setpts=N/{FPS}/TB," if fr else f"{vsrc}"
    fc = (f"{pre}fps={FPS},setpts=PTS-STARTPTS,split[a][b];"
          f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:2,eq=brightness=-0.28[bg];"
          f"[b]crop={cw}:{sh}:{x0}:0,scale=w='trunc({W}*({zexp})/2)*2':h='trunc({fh}*({zexp})/2)*2':eval=frame,"
          f"crop={W}:{fh}:(iw-{W})/2:(ih-{fh})/2")
    if s.get("eq"):
        fc += "," + s["eq"]
    if bw:
        fc += f",hue=s=0:enable='between(t,{bw[0]},{bw[1]})'"
    fc += "[fg];[bg][fg]overlay=0:" + str(fy) + "[v0]"
    last = "v0"
    for k, (p, t0, t1) in enumerate(layers):
        fc += f";[{last}][{k + 2}:v]overlay=0:0:enable='between(t,{t0},{t1})'[v{k + 1}]"
        last = f"v{k + 1}"
    if s.get("flash", True):
        fc += f";[{last}]drawbox=x=0:y=0:w=iw:h=ih:color=white@0.55:t=fill:enable='lt(t,0.07)'[vf]"; last = "vf"
    # audio + bleeps
    af = "[1:a]aresample=48000,asetpts=PTS-STARTPTS"
    beeps = []
    for b0, b1 in s.get("bleep", []):
        r0, r1 = b0 - ss, b1 - ss
        af += f",volume=0:enable='between(t,{r0:.2f},{r1:.2f})'"
        beeps.append((r0, r1))
    af += "[a0]"
    fc += ";" + af
    alast = "a0"
    if beeps:
        expr = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in beeps)
        fc += f";sine=f=1000:sample_rate=48000:d={dur},volume=0.25,volume='{expr}':eval=frame[bp];[a0][bp]amix=inputs=2:duration=first:normalize=0[a1]"
        alast = "a1"
    out = f"{TMP}/seg{i}.mp4"
    run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", fc, "-map", f"[{last}]", "-map", f"[{alast}]",
         "-t", str(dur), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", out])
    return out


def end_seg(spec, n):
    e = spec["end"]; dur = e.get("dur", 1.5)
    s = dict(spec["segs"][e.get("bg_from", 0)])
    # background = the opening frame (loop feel) dimmed with question
    p = f"{TMP}/end.png"; end_layer(spec).save(p)
    src = s["src"]
    out = f"{TMP}/seg{n}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/seg0.mp4", "-loop", "1", "-t", str(dur), "-i", p,
         "-filter_complex", f"[0:v]trim=end_frame=1,loop=loop=-1:size=1,trim=duration={dur},setpts=N/{FPS}/TB[b];[b][1:v]overlay=0:0[v];"
         f"anullsrc=r=48000:cl=stereo,atrim=duration={dur}[a]",
         "-map", "[v]", "-map", "[a]", "-t", str(dur), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", out])
    return out


def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    segs = [seg_video(i, s, spec) for i, s in enumerate(spec["segs"])]
    if spec.get("end"):
        segs.append(end_seg(spec, len(segs)))
    lst = f"{TMP}/list.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in segs))
    cat = f"{TMP}/cat.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", cat])
    lufs = spec.get("lufs", -16)
    run(["ffmpeg", "-v", "error", "-y", "-i", cat, "-c:v", "copy", "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out])
    print("done", out)


if __name__ == "__main__":
    main()
