"""Renderer for Unsolved Universe "The Warp Drive Ledger" (Parts 1/2): smooth Ken Burns shots, chapter-timed picture plan,
claim chips, captions, synthesised score with the narration ducking it.

    .venv\\Scripts\\python tools\\warp_fast.py 1 [--allow-missing]     # -> part1/warp_part1.mp4 + .en.srt
    .venv\\Scripts\\python tools\\warp_fast.py 2
    .venv\\Scripts\\python tools\\warp_fast.py 1 --music-test          # audio only: narration + score -> part1/warp_part1_music_test.mp3
Pictures: Flow art in `Flow` (Part 1) / `Flow 2` (Part 2), numbered 1-16 (core) and 17-24 (optional extras that replace a generic real
photo); real photos in partN/real_images named NN_P1-xx_name.jpg (plan id in the name). Each plan id is one slot; slots are laid out in
plan order across their chapter's time window (the cues of that chapter). No image is used twice. Missing slots stop the render unless
--allow-missing.
Narration file: PARTn_NARRATION.md (## CUE blocks with LABEL: and MUSIC: lines).
"""
import glob, json, os, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from alien_audio import cues as _cues
import alien_audio
from uu_music import make_music

PROJ = r"D:\Claude Project\Unsolved Universe\warp-drive-ledger"
alien_audio.PROJ = PROJ
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FPS, W, H = 30, 1920, 1080
CW, CH = 2400, 1350
WORKERS = 6
MUSIC_GAIN = 1.25

# plan id numbers (beat sheet section 9) for the 16 core Flow images, in Flow numbering order
CORE = {1: [1, 4, 6, 10, 12, 16, 20, 23, 25, 32, 34, 39, 41, 44, 45, 46],
        2: [1, 7, 9, 11, 13, 15, 17, 19, 23, 24, 27, 31, 34, 36, 39, 43]}
EXTRA = {1: [13, 17, 18, 26, 30, 36, 37, 31],            # Flow 17-24 replace these slots
         2: [3, 4, 12, 14, 20, 21, 42, 46]}
CHAPTERS = {  # (first plan id, last plan id, first cue, last cue)
    1: [(1, 8, 1, 5), (9, 14, 6, 7), (15, 22, 8, 10), (23, 24, 11, 11), (25, 31, 12, 14), (32, 38, 15, 16), (39, 43, 17, 18), (44, 46, 19, 20)],
    2: [(1, 6, 1, 2), (7, 10, 3, 3), (11, 16, 4, 5), (17, 22, 6, 7), (23, 23, 8, 8), (24, 33, 9, 11), (34, 38, 12, 13), (39, 42, 14, 15), (43, 46, 16, 16)],
}
COL = {"PROVEN": "&H5AC85A&", "MEASURED": "&HFFB14F&", "PROPOSED": "&H27A8F5&", "SPECULATION": "&HE060A8&"}


def parse_cues(part):
    t = open(f"{PROJ}\\PART{part}_NARRATION.md", encoding="utf-8").read()
    out = []
    for m in re.finditer(r"## CUE[^\n]*\n(.*?)\nMUSIC: ([^\n]*)\n(?:LABEL: ([^\n]*)\n)?", t, re.S):
        mu = m.group(2)
        lv = float(re.search(r"level=([\d.]+)", mu).group(1))
        hits = re.findall(r"(riser|impact|sting):(end|\+[\d.]+)", mu)
        out.append({"text": m.group(1), "level": lv, "hits": hits, "label": (m.group(3) or "").strip()})
    return out


def chip_of(label):
    m = re.match(r"(PROVEN|MEASURED|PROPOSED|SPECULATION|contested)\b(.*)", label)
    if not m:
        return None
    lab = "PROPOSED" if m.group(1) == "contested" else m.group(1)
    rest = re.sub(r"\[[^\]]*\]", "", m.group(2)).strip(" ;()")
    rest = rest.replace("; ", " / ")[:60]
    return lab, rest


def make_score(part, S, DUR, cues, out_wav):
    sections, hits = [], []
    for i, c in enumerate(cues):
        a = S[i]; b = S[i + 1] if i + 1 < len(S) else DUR
        sections.append((a, b, c["level"]))
        for kind, when in c["hits"]:
            hits.append((b if when == "end" else a + float(when[1:]), kind))
    return make_music(DUR, out_wav, hits=hits, sections=sections, bpm=84, seed=part)


def mix_filter(duck_in="[1:a]"):
    return (f"{duck_in}asplit=2[n1][n2];[2:a]volume={MUSIC_GAIN}[m];"
            "[m][n2]sidechaincompress=threshold=0.04:ratio=4:attack=30:release=500:makeup=1[duck];"
            "[n1][duck]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-2:LRA=11[a]")


def clean_flow(src, dst):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    pw = ph = 190
    im.paste(im.crop((w - 2 * pw - 40, h - ph, w - pw - 40, h)), (w - pw, h - ph, w, h))
    im.save(dst, quality=95)


def fit_still(src, dst, cover):
    im = Image.open(src).convert("RGB")
    if cover:
        s = max(CW / im.width, CH / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        l, t = (im.width - CW) // 2, (im.height - CH) // 2
        im.crop((l, t, l + CW, t + CH)).save(dst, quality=93)
    else:
        s = min(int(CW * 0.90) / im.width, int(CH * 0.90) / im.height)
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        c = Image.new("RGB", (CW, CH), (0, 0, 0))
        c.paste(im, ((CW - im.width) // 2, (CH - im.height) // 2))
        c.save(dst, quality=93)


def run(part, allow_missing=False, music_test=False):
    P = f"{PROJ}\\part{part}"; A = f"{P}\\audio"
    B = f"{P}\\build\\" + ("preview" if allow_missing else "fast")   # previews never share the real shot cache
    TAG = "_PREVIEW" if allow_missing else ""
    os.makedirs(B, exist_ok=True)
    beats = json.load(open(f"{A}\\beats.json"))
    S, DUR = beats["S"], beats["dur"]
    cues = parse_cues(part)
    assert len(cues) == len(S), f"{len(cues)} narration cues vs {len(S)} audio lines: regenerate the audio"
    score = f"{B}\\score.wav"
    make_score(part, S, DUR, cues, score)
    if music_test:
        out = f"{P}\\warp_part{part}_music_test.mp3"
        subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", f"{A}\\narration.mp3", "-i", score, "-f", "lavfi", "-t", "1", "-i", "anullsrc",
                        "-filter_complex", mix_filter("[0:a]").replace("[2:a]", "[1:a]"), "-map", "[a]", "-b:a", "160k", out], check=True)
        print("music test ->", out); return

    # ---- slots (plan ids) -> pictures
    flowdir = next((d for d in (f"{PROJ}\\Flow part {part}", f"{PROJ}\\Flow" if part == 1 else f"{PROJ}\\Flow 2") if os.path.isdir(d)), None)
    if not flowdir:
        sys.exit("no Flow folder found (expected 'Flow part N')")
    slot = {}
    for f in glob.glob(f"{flowdir}\\*_2K*.jpg") + glob.glob(f"{flowdir}\\*.png"):
        n = int(re.match(r"(\d+)_", os.path.basename(f)).group(1))
        pid = CORE[part][n - 1] if n <= 16 else EXTRA[part][n - 17]
        d = f"{B}\\flow_{n:02d}.jpg"; clean_flow(f, d)
        slot[pid] = ("flow", d)
    for f in sorted(glob.glob(f"{P}\\real_images\\[0-9]*_P{part}-*.jpg")):
        pid = int(re.search(rf"_P{part}-(\d+)", os.path.basename(f)).group(1))
        if pid not in slot:                                 # an optional Flow extra overrides the real photo
            slot[pid] = ("real", f)
    chap = CHAPTERS[part]
    missing = [pid for (a, b, _, _) in chap for pid in range(a, b + 1) if pid not in slot]
    if missing and not allow_missing:
        sys.exit(f"STOP: no picture for plan slots {missing} (add Flow images or real photos, or use --allow-missing)")
    shots, g = [], 0
    for (a, b, c0, c1) in chap:
        ids = [p for p in range(a, b + 1) if p in slot]
        if not ids:
            continue
        t0 = 0.0 if c0 == 1 else S[c0 - 1]
        t1 = S[c1] if c1 < len(S) else DUR
        for j, pid in enumerate(ids):
            kind, src = slot[pid]
            shots.append({"i": g, "pid": pid, "kind": kind, "src": src,
                          "a": t0 + (t1 - t0) * j / len(ids), "b": t0 + (t1 - t0) * (j + 1) / len(ids)})
            g += 1
    for sh in shots:
        sh["n"] = round(sh["b"] * FPS) - round(sh["a"] * FPS)
    print(f"part {part}: {len(shots)} pictures for {DUR:.1f} s (flow {sum(s['kind']=='flow' for s in shots)}, real {sum(s['kind']=='real' for s in shots)}); missing {missing}")

    from alien_kb import kb_render

    def render(sh):
        out = f"{B}\\shot_{sh['i']:03d}.mp4"
        if os.path.exists(out) and os.path.getsize(out) > 1000:
            return out
        st = f"{B}\\still_{sh['i']:03d}.jpg"
        fit_still(sh["src"], st, cover=(sh["kind"] == "flow"))
        kb_render(st, out, sh["n"], W, H, sh["i"], FPS)
        return out
    t = time.time()
    with ThreadPoolExecutor(WORKERS) as ex:
        outs = list(ex.map(render, shots))
    print(f"shots rendered in {time.time()-t:.0f} s")
    open(f"{B}\\concat.txt", "w").write("".join(f"file '{o.replace(chr(92), '/')}'\n" for o in outs))
    vid = f"{B}\\video_all.mp4"
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{B}\\concat.txt", "-c", "copy", vid], check=True)

    # ---- captions + chips
    words = json.load(open(f"{A}\\words.json", encoding="utf-8"))
    ms = lambda s: int(round(s * 1000))
    tcs = lambda s: f"{ms(s)//3600000:02d}:{ms(s)//60000%60:02d}:{ms(s)//1000%60:02d},{ms(s)%1000:03d}"
    tca = lambda s: f"{int(s//3600)}:{int(s%3600//60):02d}:{int(round(s%60*100))/100:05.2f}"
    nrm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
    al = []
    for i, c in enumerate(cues):
        tw = [w for w in words if w["line"] == i]; p = 0
        for tok in c["text"].split():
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
        if re.search(r"[.?!]$", w["text"]) or len(cur) >= 9 or (len(cur) >= 5 and re.search(r"[,;:]$", w["text"])):
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    ev, srt = [], []
    for n, gp in enumerate(groups, 1):
        a = gp[0]["offset_s"]; b = gp[-1]["offset_s"] + gp[-1]["duration_s"] + 0.15
        if n < len(groups): b = min(b, groups[n][0]["offset_s"])
        txt = " ".join(x["text"] for x in gp)
        ev.append(f"Dialogue: 0,{tca(a)},{tca(b)},Cap,,0,0,0,,{txt}"); srt.append(f"{n}\n{tcs(a)} --> {tcs(b)}\n{txt}\n")
    for i, c in enumerate(cues):
        ch = chip_of(c["label"])
        if ch:
            a = S[i] + 0.6; b = min(a + 5.0, (S[i + 1] if i + 1 < len(S) else DUR) - 0.2)
            ev.append(f"Dialogue: 1,{tca(a)},{tca(b)},Chip{ch[0]},,0,0,0,,{ch[0]}" + (f"  ·  {ch[1]}" if ch[1] else ""))
    styles = ["Style: Cap,Arial,46,&H00FFFFFF,&H000000FF,&H00000000,&HA0000000,-1,0,0,0,100,100,0,0,1,3,1,2,120,120,70,1"]
    for lab, col in COL.items():
        styles.append(f"Style: Chip{lab},Arial,34,&H00101010,&H000000FF,{col.replace('&H','&H00')[:-1]}&,&H00000000,-1,0,0,0,100,100,0,0,3,10,0,7,60,60,60,1")
    ass = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\n\n[V4+ Styles]\n"
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
           + "\n".join(styles) + "\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "\n".join(ev) + "\n")
    open(f"{B}\\subs.ass", "w", encoding="utf-8").write(ass)
    open(f"{P}\\warp_part{part}{TAG}.en.srt", "w", encoding="utf-8").write("\n".join(srt))

    final = f"{P}\\warp_part{part}{TAG}.mp4"
    fc = "[0:v]ass=subs.ass[v];" + mix_filter("[1:a]").replace("[2:a]", "[2:a]")
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", vid, "-i", f"{A}\\narration.mp3", "-i", score,
           "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-movflags", "+faststart", "-t", f"{DUR:.2f}", final]
    t = time.time()
    r = subprocess.run(cmd, cwd=B, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-800:])
    print(f"final pass {time.time()-t:.0f} s -> {final}")


if __name__ == "__main__":
    run(int(sys.argv[1]), allow_missing="--allow-missing" in sys.argv, music_test="--music-test" in sys.argv)
