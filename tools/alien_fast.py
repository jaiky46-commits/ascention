"""FAST renderer for Unsolved Universe "What Would an Alien Even Be?" Parts 1/2 (ffmpeg Ken Burns, parallel shots).

    .venv\\Scripts\\python tools\\alien_fast.py 1        # Part 1 -> part1/alien_part1.mp4 (+ .en.srt)
    .venv\\Scripts\\python tools\\alien_fast.py 2        # Part 2
Why: HyperFrames costs ~3.5 min of render per video-minute; this path renders each shot in its own ffmpeg
process (zoompan) in parallel, then one final pass burns captions + claim chips and mixes narration + a quiet synth bed.
Inputs: partN/audio/{narration.mp3,beats.json,words.json}, Flow / "Flow 2" art (sparkle mark painted out),
partN/real_images (shown on plain black, never stretched). Every image used once; render stops if a cue has no picture.
"""
import glob, json, os, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

PROJ = r"D:\Claude Project\Unsolved Universe\what-is-an-alien"
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FPS, W, H = 30, 1920, 1080
CW, CH = 2400, 1350                       # still canvas (1.25x) that zoompan moves over
WORKERS = 6
NAVY = (8, 23, 38)

CHIPS = {  # cue key -> (label, text, seconds after cue start)
 1: {"4": ("SPECULATION", "Lowell's irrigation-canal Martians", 6),
     "6": ("PROVEN", "Mariner 4: a cratered, thin-aired Mars", 4),
     "9": ("PROVEN", "Ra as a documented Egyptian belief", 3),
     "10": ("PROPOSED", "Ancient-astronaut reading: no evidence found", 3),
     "12": ("PROVEN", "Merer's logbook: oldest inscribed papyri found in Egypt", 3),
     "13": ("PROVEN", "Giza workers' town: paid labourers", 3),
     "14": ("PROVEN", "Mainstream Egyptology rejects the visitor idea", 2)},
 2: {"3": ("MEASURED", "Cheyava Falls: biological origin unproven", 8),
     "5": ("MEASURED", "Enceladus phosphate: no evidence of life", 12),
     "6": ("PROPOSED", "Silicon-based life: not a plausible main building block", 10),
     "8": ("SPECULATION", "Life in methane: a hypothesis, no sign found", 3),
     "9": ("SPECULATION", "Sagan and Salpeter, 1976: a thought experiment", 4),
     "10": ("MEASURED", "7 candidates; authors: 'definitely premature'", 4),
     "11": ("PROPOSED", "Shadow biosphere: no evidence", 4),
     "13": ("PROPOSED", "NASA's working definition of life", 2)},
}
COL = {"PROVEN": "&H5AC85A&", "MEASURED": "&HFFB14F&", "PROPOSED": "&H27A8F5&", "SPECULATION": "&HE060A8&"}  # BGR


def ck(label):  # "CUE 5b (x)" -> "5b"
    return re.match(r"CUE\s+(\d+b?)", label).group(1)


def clean_flow(src, dst):
    """Paint the Gemini sparkle (bottom-right) out with the art's own background from just to its left."""
    im = Image.open(src).convert("RGB")
    w, h = im.size
    pw, ph = 190, 190
    box = (w - pw, h - ph, w, h)
    donor = im.crop((w - 2 * pw - 40, h - ph, w - pw - 40, h))
    im.paste(donor, box)
    im.save(dst, quality=95)


def fit_still(src, dst, cover):
    im = Image.open(src).convert("RGB")
    if cover:
        s = max(CW / im.width, CH / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        l, t = (im.width - CW) // 2, (im.height - CH) // 2
        im.crop((l, t, l + CW, t + CH)).save(dst, quality=93)
    else:
        mw, mh = int(CW * 0.90), int(CH * 0.90)
        s = min(mw / im.width, mh / im.height)
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        c = Image.new("RGB", (CW, CH), (0, 0, 0))
        c.paste(im, ((CW - im.width) // 2, (CH - im.height) // 2))
        c.save(dst, quality=93)


def motion(k, n):
    z = [
     f"z='min(1.0+0.0011*on,1.28)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",                          # push in
     f"z='1.18':x='(iw-iw/zoom)*on/{n}':y='ih/2-(ih/zoom/2)'",                                          # pan left->right
     f"z='max(1.28-0.0011*on,1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",                          # pull out
     f"z='1.18':x='(iw-iw/zoom)*(1-on/{n})':y='ih/2-(ih/zoom/2)'",                                      # pan right->left
     f"z='min(1.0+0.0010*on,1.25)':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{n})'",                    # push in, drift up
    ]
    return z[k % len(z)]


def run(part):
    P = f"{PROJ}\\part{part}"
    A = f"{P}\\audio"
    B = f"{P}\\build\\fast"
    os.makedirs(B, exist_ok=True)
    beats = json.load(open(f"{A}\\beats.json"))
    S, DUR, labels = beats["S"], beats["dur"], beats["labels"]
    keys = [ck(l) for l in labels]
    words = json.load(open(f"{A}\\words.json", encoding="utf-8"))
    flowdir = f"{PROJ}\\Flow" if part == 1 else f"{PROJ}\\Flow 2"

    # ---- gather pictures per cue
    pics = {k: [] for k in keys}
    flows = sorted(glob.glob(f"{flowdir}\\*_2K*.jpg"), key=lambda f: int(re.match(r"(\d+)_", os.path.basename(f)).group(1)))
    for f in flows:
        n = re.match(r"(\d+)_", os.path.basename(f)).group(1)
        if n not in pics:
            sys.exit(f"Flow image {n} has no cue")
        d = f"{B}\\flow_{int(n):02d}.jpg"
        clean_flow(f, d)
        pics[n].append(("flow", d))
    for f in sorted(glob.glob(f"{P}\\real_images\\[0-9]*_cue*.jpg")):
        m = re.search(r"_cue0*(\d+)(b?)_", os.path.basename(f))
        k = m.group(1) + m.group(2)
        if k not in pics:
            sys.exit(f"real image {f} -> cue {k} not in narration")
        pics[k].append(("real", f))
    if part == 2 and not pics["14b"]:          # 14b has no picture of its own: split the two Hubble photos
        moved = [p for p in pics["14"] if p[0] == "real"]
        if len(moved) >= 2:
            pics["14"].remove(moved[-1]); pics["14b"].append(moved[-1])
    # crop the radar image's white corners (Part 2 Ligeia)
    empty = [k for k in keys if not pics[k]]
    if empty:
        sys.exit(f"STOP: cues with no picture: {empty}")
    allp = [p for k in keys for p in pics[k]]
    print(f"part {part}: {len(allp)} distinct pictures for {DUR:.1f} s  (flow {sum(p[0]=='flow' for p in allp)}, real {sum(p[0]=='real' for p in allp)})")

    # ---- shot table with cumulative-clock frames
    shots, g = [], 0
    for i, k in enumerate(keys):
        t0 = 0.0 if i == 0 else S[i]
        t1 = S[i + 1] if i + 1 < len(S) else DUR
        n = len(pics[k]);
        for j, (kind, src) in enumerate(pics[k]):
            a, b = t0 + (t1 - t0) * j / n, t0 + (t1 - t0) * (j + 1) / n
            shots.append({"i": g, "cue": k, "kind": kind, "src": src, "a": a, "b": b})
            g += 1
    for sh in shots:
        sh["f0"], sh["f1"] = round(sh["a"] * FPS), round(sh["b"] * FPS)
        sh["n"] = sh["f1"] - sh["f0"]

    def render(sh):
        out = f"{B}\\shot_{sh['i']:03d}.mp4"
        if os.path.exists(out) and os.path.getsize(out) > 1000:
            return out
        still = f"{B}\\still_{sh['i']:03d}.jpg"
        fit_still(sh["src"], still, cover=(sh["kind"] == "flow"))
        from alien_kb import kb_render
        kb_render(still, out, sh["n"], W, H, sh["i"], FPS)
        return out

    t = time.time()
    with ThreadPoolExecutor(WORKERS) as ex:
        outs = list(ex.map(render, shots))
    print(f"shots rendered in {time.time()-t:.0f} s")
    lst = f"{B}\\concat.txt"
    open(lst, "w").write("".join(f"file '{o.replace(chr(92), '/')}'\n" for o in outs))
    vid = f"{B}\\video_all.mp4"
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)

    # ---- captions (+ claim chips) as ASS, SRT
    def tc(s, ass=True):
        h, m, sec = int(s // 3600), int(s % 3600 // 60), s % 60
        return f"{h}:{m:02d}:{sec:05.2f}" if ass else f"{int(round(s*1000))//3600000:02d}:{int(round(s*1000))//60000%60:02d}:{int(round(s*1000))//1000%60:02d},{int(round(s*1000))%1000:03d}"
    # edge-tts word timings carry no punctuation: re-attach the script's own words (and punctuation) to the timings
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from alien_audio import cues as _cues
    nrm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
    aligned = []
    for i, (_, text) in enumerate(_cues(part)):
        tw = [w for w in words if w["line"] == i]
        p = 0
        for tok in text.split():
            tgt = nrm(tok)
            if not tgt or p >= len(tw):
                if aligned: aligned[-1]["text"] += " " + tok
                continue
            s0, acc = p, ""
            while p < len(tw) and len(acc) < len(tgt):
                acc += nrm(tw[p]["text"]); p += 1
            aligned.append({"text": tok, "offset_s": tw[s0]["offset_s"],
                            "duration_s": tw[p - 1]["offset_s"] + tw[p - 1]["duration_s"] - tw[s0]["offset_s"], "line": i})
    words = aligned
    groups, cur = [], []
    for w in words:
        cur.append(w)
        end = re.search(r"[.?!]$", w["text"])
        if end or len(cur) >= 9 or (len(cur) >= 5 and re.search(r"[,;:]$", w["text"])):
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    ev, srt = [], []
    for n, gp in enumerate(groups, 1):
        a = gp[0]["offset_s"]; b = gp[-1]["offset_s"] + gp[-1]["duration_s"] + 0.15
        if n < len(groups): b = min(b, groups[n][0]["offset_s"])
        txt = " ".join(x["text"] for x in gp)
        ev.append(f"Dialogue: 0,{tc(a)},{tc(b)},Cap,,0,0,0,,{txt}")
        srt.append(f"{n}\n{tc(a,False)} --> {tc(b,False)}\n{txt}\n")
    for i, k in enumerate(keys):
        c = CHIPS[part].get(k)
        if c:
            a = S[i] + 0.6; b = a + c[2]
            ev.append(f"Dialogue: 1,{tc(a)},{tc(b)},Chip{c[0]},,0,0,0,,{c[0]}  ·  {c[1]}")
    styles = ["Style: Cap,Arial,46,&H00FFFFFF,&H000000FF,&H00000000,&HA0000000,-1,0,0,0,100,100,0,0,1,3,1,2,120,120,70,1"]
    for lab, col in COL.items():
        styles.append(f"Style: Chip{lab},Arial,34,&H00101010,&H000000FF,{col.replace('&H','&H00')[:-1]}&,&H00000000,-1,0,0,0,100,100,0,0,3,10,0,7,60,60,60,1")
    ass = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\n\n[V4+ Styles]\n"
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
           + "\n".join(styles) + "\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "\n".join(ev) + "\n")
    open(f"{B}\\subs.ass", "w", encoding="utf-8").write(ass)
    open(f"{P}\\alien_part{part}.en.srt", "w", encoding="utf-8").write("\n".join(srt))

    # ---- final: burn captions, mix narration + quiet synth bed
    final = f"{P}\\alien_part{part}.mp4"
    bed = ("[2:a][3:a][4:a]amix=inputs=3:normalize=0,lowpass=f=700,tremolo=f=0.12:d=0.5,volume=0.20,"
           f"afade=t=in:d=4,afade=t=out:st={DUR-5:.2f}:d=5[bed];")
    fc = ("[0:v]ass=subs.ass[v];" + bed + "[1:a]aresample=44100[n];[n][bed]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", vid, "-i", f"{A}\\narration.mp3",
           "-f", "lavfi", "-t", f"{DUR:.2f}", "-i", "sine=f=110:sample_rate=44100",
           "-f", "lavfi", "-t", f"{DUR:.2f}", "-i", "sine=f=164.81:sample_rate=44100",
           "-f", "lavfi", "-t", f"{DUR:.2f}", "-i", "sine=f=220:sample_rate=44100",
           "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{DUR:.2f}", final]
    t = time.time()
    r = subprocess.run(cmd, cwd=B, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-800:])
    print(f"final pass {time.time()-t:.0f} s -> {final}")


if __name__ == "__main__":
    run(int(sys.argv[1]))
