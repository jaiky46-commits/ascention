"""Six 9:16 Shorts for "What Would an Alien Even Be?" built from the long videos' Flow art + real photos (no new Flow images).

    .venv\\Scripts\\python tools\\alien_shorts.py 1 2 3          # Part 1 Shorts   (use 4 5 6 for Part 2)
Source: SHORTS.md (CUE text, IMAGE: P1#n / P2#n, Cover hook). Needs part1/part2 `build/fast/flow_NN.jpg` (made by alien_fast.py).
Output: <project>/shorts/shortN_*.mp4, .en.srt, _cover.jpg
"""
import asyncio, glob, json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alien_audio import say, dur, FFMPEG, MASTER, GAP

PROJ = r"D:\Claude Project\Unsolved Universe\what-is-an-alien"
W, H, FPS = 1080, 1920, 30
CW, CH = 1350, 2400
HEAD, TAIL, SGAP = 0.3, 0.9, 0.28
COVER_CROP = {1: (0.38, 0.50, 1.35), 2: (0.45, 0.52, 1.45), 3: (0.50, 0.38, -1500), 4: (0.50, 0.40, 1.9), 5: (0.50, 0.80, 1.7), 6: (0.50, 0.50, 1.5)}
ACCENT = {1: (255, 170, 60), 2: (255, 200, 70), 3: (90, 220, 255), 4: (255, 110, 90), 5: (255, 150, 60), 6: (120, 255, 200)}


def parse():
    t = open(f"{PROJ}\\SHORTS.md", encoding="utf-8").read()
    out = {}
    for m in re.finditer(r"## SHORT (\d) — \"([^\"]+)\"\nCover hook: ([^\n]+)\nCOVER: ([^\n]+)\n(.*?)(?=\n## SHORT|\Z)", t, re.S):
        n = int(m.group(1))
        cues = re.findall(r"CUE \d — ([^\n]+)\nIMAGE: ([^\n]+)", m.group(5))
        out[n] = {"title": m.group(2), "hook": m.group(3).strip(), "cover": m.group(4), "cues": cues}
    return out


def resolve(spec):
    m = re.match(r"P(\d)#(\d+)", spec)
    if m:
        return f"{PROJ}\\part{m.group(1)}\\build\\fast\\flow_{int(m.group(2)):02d}.jpg", "flow"
    if "Perseverance" in spec:
        return sorted(glob.glob(f"{PROJ}\\part2\\real_images\\*cue04_*"))[0], "real"
    raise SystemExit(f"unknown image spec: {spec}")


def still(src, kind, dst, k):
    im = Image.open(src).convert("RGB")
    bg = (8, 23, 38) if kind == "flow" else (0, 0, 0)
    c = Image.new("RGB", (CW, CH), bg)
    tw = 2000 if kind == "flow" else int(CW * 0.98)
    s = tw / im.width
    if kind == "real" and im.height * s > CH * 0.6:
        s = CH * 0.6 / im.height
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    c.paste(im, ((CW - im.width) // 2, (CH - im.height) // 2))
    c.save(dst, quality=93)


def motion(k, n):
    return [f"z='min(1.0+0.0012*on,1.30)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",
            f"z='max(1.30-0.0012*on,1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",
            f"z='1.15':x='(iw-iw/zoom)*on/{n}':y='ih/2-(ih/zoom/2)'",
            f"z='1.15':x='(iw-iw/zoom)*(1-on/{n})':y='ih/2-(ih/zoom/2)'"][k % 4]


def cover(n, d, out):
    spec = d["cover"].split()[0]                      # "P1#3"
    src, _ = resolve(spec)
    cx, cy, z = COVER_CROP[n]
    im = Image.open(src).convert("RGB")
    if z < 0:                                   # band mode: wide art on a navy canvas (keeps both subjects in frame)
        bw = int(-z)
        band = im.resize((bw, round(im.height * bw / im.width)), Image.LANCZOS)
        cv = Image.new("RGB", (W, H), (8, 23, 38))
        cv.paste(band, ((W - bw) // 2, int(H * cy - band.height / 2)))
        im = cv
    else:
        cw = im.height * 9 / 16 / z
        ch = im.height / z
        l = min(max(cx * im.width - cw / 2, 0), im.width - cw)
        t = min(max(cy * im.height - ch / 2, 0), im.height - ch)
        im = im.crop((int(l), int(t), int(l + cw), int(t + ch))).resize((W, H), Image.LANCZOS)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for y in range(H // 2, H):
        gd.line([(0, y), (W, y)], fill=(4, 10, 20, int(235 * ((y - H // 2) / (H // 2)) ** 1.4)))
    im = Image.alpha_composite(im.convert("RGBA"), g)
    dr = ImageDraw.Draw(im)
    fs = 170 if len(d["hook"]) < 24 else 140
    font = ImageFont.truetype("C:/Windows/Fonts/impact.ttf", fs)
    words = d["hook"].split()
    lines, cur = [], ""
    for w in words:
        if dr.textlength((cur + " " + w).strip(), font=font) > W - 120 and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    y = int(H * 0.70)
    for i, ln in enumerate(lines):
        x = (W - dr.textlength(ln, font=font)) / 2
        dr.text((x, y), ln, font=font, fill=(255, 255, 255) if i < len(lines) - 1 else ACCENT[n],
                stroke_width=9, stroke_fill=(0, 0, 0))
        y += fs + 20
    im.convert("RGB").save(out, quality=94)


async def audio(n, d, A):
    os.makedirs(A, exist_ok=True)
    t, parts, words, starts = HEAD, [], [], []
    for i, (text, _) in enumerate(d["cues"]):
        p = f"{A}\\s{n}_{i}.mp3"
        w = await say(text, p)
        L = dur(p)
        starts.append(t); parts.append((p, t))
        words += [{**x, "offset_s": x["offset_s"] + t, "line": i} for x in w]
        t += L + SGAP
    total = round(t - SGAP + TAIL, 2)
    inp, filt, lab = [], "", []
    for i, (p, s) in enumerate(parts):
        inp += ["-i", p]; filt += f"[{i}:a]aresample=24000,adelay={int(s*1000)}|{int(s*1000)}[d{i}];"; lab.append(f"[d{i}]")
    filt += "".join(lab) + f"amix=inputs={len(parts)}:duration=longest:normalize=0,{MASTER},apad,atrim=0:{total},loudnorm=I=-16:TP=-1.5:LRA=11[out]"
    nar = f"{A}\\narration_{n}.mp3"
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", *inp, "-filter_complex", filt, "-map", "[out]", "-b:a", "192k", nar], check=True)
    return nar, total, starts, words


def build(n, d):
    OUT = f"{PROJ}\\shorts"; B = f"{OUT}\\build_{n}"; os.makedirs(B, exist_ok=True)
    nar, total, S, words = asyncio.run(audio(n, d, B))
    nrm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
    al = []
    for i, (text, _) in enumerate(d["cues"]):
        tw = [w for w in words if w["line"] == i]; p = 0
        for tok in text.split():
            tg = nrm(tok)
            if not tg or p >= len(tw):
                if al: al[-1]["text"] += " " + tok
                continue
            s0, acc = p, ""
            while p < len(tw) and len(acc) < len(tg):
                acc += nrm(tw[p]["text"]); p += 1
            al.append({"text": tok, "offset_s": tw[s0]["offset_s"], "duration_s": tw[p-1]["offset_s"] + tw[p-1]["duration_s"] - tw[s0]["offset_s"]})
    groups, cur = [], []
    for w in al:
        cur.append(w)
        if re.search(r"[.?!]$", w["text"]) or len(cur) >= 5 or (len(cur) >= 3 and re.search(r"[,;:]$", w["text"])):
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    tc = lambda s: f"{int(s//3600)}:{int(s%3600//60):02d}:{s%60:05.2f}"
    tcs = lambda s: f"{int(round(s*1000))//3600000:02d}:{int(round(s*1000))//60000%60:02d}:{int(round(s*1000))//1000%60:02d},{int(round(s*1000))%1000:03d}"
    ev, srt = [], []
    for k, gp in enumerate(groups, 1):
        a = gp[0]["offset_s"]; b = gp[-1]["offset_s"] + gp[-1]["duration_s"] + 0.12
        if k < len(groups): b = min(b, groups[k][0]["offset_s"])
        txt = " ".join(x["text"] for x in gp)
        ev.append(f"Dialogue: 0,{tc(a)},{tc(b)},Cap,,0,0,0,,{txt}"); srt.append(f"{k}\n{tcs(a)} --> {tcs(b)}\n{txt}\n")
    ass = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\n"
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
           "Style: Cap,Arial,72,&H00FFFFFF,&H000000FF,&H00000000,&HA0000000,-1,0,0,0,100,100,0,0,1,5,1,2,70,70,300,1\n\n"
           "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "\n".join(ev) + "\n")
    open(f"{B}\\subs.ass", "w", encoding="utf-8").write(ass)
    slug = re.sub(r"[^a-z0-9]+", "-", d["title"].lower()).strip("-")
    open(f"{OUT}\\short{n}_{slug}.en.srt", "w", encoding="utf-8").write("\n".join(srt))
    cover(n, d, f"{OUT}\\short{n}_{slug}_cover.jpg")

    # shots: one picture per cue, cumulative-clock frames
    bounds = [0.0] + S[1:] + [total]
    jobs = []
    for i, (_, spec) in enumerate(d["cues"]):
        src, kind = resolve(spec)
        f0, f1 = round(bounds[i] * FPS), round(bounds[i + 1] * FPS)
        jobs.append((i, src, kind, f1 - f0))

    def go(j):
        i, src, kind, nfr = j
        st = f"{B}\\still_{i}.jpg"; still(src, kind, st, i)
        o = f"{B}\\shot_{i}.mp4"
        from alien_kb import kb_render
        kb_render(st, o, nfr, W, H, n + i, FPS)
        return o
    with ThreadPoolExecutor(4) as ex:
        outs = list(ex.map(go, jobs))
    open(f"{B}\\concat.txt", "w").write("".join(f"file '{o.replace(chr(92), '/')}'\n" for o in outs))
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{B}\\concat.txt", "-c", "copy", f"{B}\\video_all.mp4"], check=True)
    final = f"{OUT}\\short{n}_{slug}.mp4"
    fc = ("[0:v]ass=subs.ass[v];[2:a][3:a]amix=inputs=2:normalize=0,lowpass=f=600,volume=0.16,afade=t=in:d=1,"
          f"afade=t=out:st={total-2:.2f}:d=2[bed];[1:a]aresample=44100[nn];[nn][bed]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")
    r = subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", "video_all.mp4", "-i", os.path.basename(nar),
                        "-f", "lavfi", "-t", f"{total}", "-i", "sine=f=110:sample_rate=44100", "-f", "lavfi", "-t", f"{total}", "-i", "sine=f=164.81:sample_rate=44100",
                        "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{total}", final], cwd=B, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-600:])
    print(f"short {n}: {total:.1f} s -> {final}")


if __name__ == "__main__":
    sh = parse()
    for a in sys.argv[1:]:
        build(int(a), sh[int(a)])
