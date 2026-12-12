# -*- coding: utf-8 -*-
r"""Renderer for the 7 two-minute Ascension Shorts of the Viral_200k plan (1080x1920, 30 fps).  Sibling of viral200k_render.py.

    .venv\Scripts\python tools\viral200k_short_render.py <slug> --plan      checks (pictures, voice, holds), ledger, subtitles, CREDITS; no render
    .venv\Scripts\python tools\viral200k_short_render.py <slug> --limit 20  render the first 20 s only (layout test)
    .venv\Scripts\python tools\viral200k_short_render.py <slug>             full render
    .venv\Scripts\python tools\viral200k_short_render.py --write-plans      write SHORT_PICTURE_PLANS.md (no voice needed)

Voice: manifests\<md stem>.json in D:\Claude Project\VoiceTest (ordered {text,hash}; wav = omni_cache\<hash>.wav), assembled exactly like the long
renderer (trim -45 dB, 0.10 s before / 0.30 s after, 0.25 s pad, 0.3 s lead, 1.25 s tail).  Pictures from plans in viral200k_short_plans.py.
HARD RULES: each picture once (within a Short and across all 7); missing voice/picture STOPS; a picture held > 9 s STOPS.  No bumper, no SFX.
"""
import glob, hashlib, json, math, os, re, shutil, subprocess, sys, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")
import numpy as np
import viral200k_short_plans as PLANS

A = r"D:\Claude Project\Ascension"
PL = os.path.join(A, "Viral_200k_Plan")
VT = r"D:\Claude Project\VoiceTest"
CACHE_DIR = os.path.join(VT, "omni_cache")
W, H, FPS = 1080, 1920, 30
SR = 24000
PAD_S = 0.25
MAX_HOLD_S = 9.0
FONT = "fonts/NotoSansTamil-Bold.ttf"
HONESTY = "ஓவியம் – கலைஞரின் கற்பனை"
STANDIN = "மாதிரிப் படம்"
CAP_MARGIN_V = 420          # caption block bottom sits 420 px above the frame bottom (y=1500), above the Shorts UI zone


# ------------------------------------------------------------------ text sources
def md_rows(stem):
    ta, en = [], []
    for l in open(os.path.join(PL, stem + ".md"), encoding="utf8").read().splitlines():
        if re.match(r"\|\s*\d+\s*\|", l):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            ta.append(c[1].replace("\u201c", "").replace("\u201d", "").replace('"', "")); en.append(c[2])
    return ta, en


def cue_files(V):
    return json.load(open(os.path.join(PL, V + "_final", "CUE_FILES.json"), encoding="utf8"))


def check_pictures(slug, quiet=False):
    """Own picture per cue: distinct inside the Short and across all 7.  Returns [(row_idx, key, file, kind)]; raises SystemExit on a duplicate / missing."""
    seen = {}
    for sl in PLANS.SHORTS:
        cf = cue_files(PLANS.SHORTS[sl]["V"])
        for ri, keys in enumerate(PLANS.flat(sl)):
            for k in keys:
                e = cf.get(k)
                if e is None or e["kind"] == "hf" or not os.path.exists(e["file"]):
                    raise SystemExit(f"STOP: {sl} row {ri + 1}: picture {k} missing / not a picture")
                md = hashlib.md5(open(e["file"], "rb").read()).hexdigest()
                if md in seen:
                    raise SystemExit(f"STOP: picture {k} ({sl} row {ri + 1}) is the same file as {seen[md]} (no picture twice)")
                seen[md] = f"{sl} row {ri + 1} key {k}"
    cf = cue_files(PLANS.SHORTS[slug]["V"])
    out = []
    for ri, keys in enumerate(PLANS.flat(slug)):
        for k in keys:
            out.append((ri, k, cf[k]["file"], cf[k]["kind"]))
    return out


# ------------------------------------------------------------------ voice ledger
def read_wav(p):
    with wave.open(p) as w:
        n, ch = w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        assert w.getframerate() == SR, p
    return a.reshape(-1, ch).mean(1) if ch > 1 else a


def write_wav(path, a):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def build_ledger(stem, ta_rows):
    man = json.load(open(os.path.join(VT, "manifests", stem + ".json"), encoding="utf8"))
    if [m["text"] for m in man] != ta_rows:
        raise SystemExit("STOP: voice manifest text differs from the md Tamil column (narration changed after the voice was made?)")
    missing = [i + 1 for i, m in enumerate(man) if not os.path.exists(os.path.join(CACHE_DIR, m["hash"] + ".wav"))]
    if missing:
        raise SystemExit(f"WAITING: voice not finished, lines not cached: {missing}")
    lines, parts, t = [], [np.zeros(int(0.3 * SR), np.float32)], 0.3
    for i, m in enumerate(man):
        a = read_wav(os.path.join(CACHE_DIR, m["hash"] + ".wav"))
        h = SR // 100
        rms = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12)
        idx = np.where(20 * np.log10(rms) > -45)[0]
        s0 = max(0, idx[0] * h - int(0.10 * SR)); s1 = min(len(a), (idx[-1] + 1) * h + int(0.30 * SR))
        a = a[s0:s1]; dur = len(a) / SR
        ws = m["text"].split()
        wt = np.array([len(w) + (4 if re.search(r"[.?!,:]$", w) else 0) for w in ws], float)
        edges = t + np.concatenate([[0], np.cumsum(wt) / wt.sum()]) * dur
        lines.append({"k": i + 1, "text": m["text"], "start_s": t, "end_s": t + dur,
                      "words": [{"text": w, "t0": float(edges[j]), "t1": float(edges[j + 1])} for j, w in enumerate(ws)]})
        parts += [a, np.zeros(int(PAD_S * SR), np.float32)]; t += dur + PAD_S
    parts.append(np.zeros(int(1.25 * SR), np.float32)); t += 1.25
    return lines, np.concatenate(parts), t


def build_cues(lines, total, pics):
    """One cue per picture.  A row with several pictures is cut at the sentence/comma boundary nearest to k/n of the row."""
    nrow = len(lines)
    rstart = [0.0 if i == 0 else lines[i]["start_s"] - PAD_S / 2 for i in range(nrow)] + [total]
    cues = []
    for ri in range(nrow):
        mine = [p for p in pics if p[0] == ri]
        n = len(mine)
        t0, t1 = rstart[ri], rstart[ri + 1]
        cuts = [t0]
        if n > 1:
            ends = [w["t1"] for w in lines[ri]["words"][:-1] if re.search(r"[.?!…,:]$", w["text"])]
            for j in range(1, n):
                tgt = t0 + (t1 - t0) * j / n
                cand = [e for e in ends if e > cuts[-1] + 2.0 and e < t1 - 2.0]
                cuts.append(min(cand, key=lambda e: abs(e - tgt)) if cand else tgt)
        cuts.append(t1)
        for j, p in enumerate(mine):
            cues.append(dict(row=ri, key=p[1], file=p[2], kind=p[3], t0=cuts[j], t1=cuts[j + 1]))
    return cues


# ------------------------------------------------------------------ pictures
VIG = None


def load_cue_image(c):
    """Returns (bgr array, mode, center_x_src) for the cue.  Flow pictures are cover-cropped (saliency centred, panned); Commons photos
    use the blurred-fill fit (portrait ones are cover-cropped)."""
    import cv2
    from PIL import Image
    im = Image.open(c["file"]).convert("RGB")
    ar = im.width / im.height
    if c["kind"].startswith("flow"):
        a = np.asarray(im)[:, :, ::-1].copy()
        g = cv2.cvtColor(cv2.resize(a, (a.shape[1] // 2, a.shape[0] // 2)), cv2.COLOR_BGR2GRAY).astype(np.float32)
        g = cv2.GaussianBlur(g, (0, 0), 3)
        en = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1))
        col = cv2.GaussianBlur(en.sum(0).reshape(1, -1), (0, 0), 6).ravel()
        win = int(a.shape[0] / 2 * 9 / 16)
        cs = np.concatenate([[0], np.cumsum(col)])
        best, bc = -1, a.shape[1] / 4
        for x in range(0, len(col) - win + 1, 4):
            cx = x + win / 2
            sc = (cs[x + win] - cs[x]) * (1 - 0.35 * abs(cx - len(col) / 2) / (len(col) / 2))
            if sc > best:
                best, bc = sc, cx
        return a, "cover", bc * 2
    if ar <= 0.75:                                   # portrait: cover-crop
        sc = max(W / im.width, H / im.height)
        im2 = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
        x0, y0 = (im2.width - W) // 2, (im2.height - H) // 2
        return np.asarray(im2.crop((x0, y0, x0 + W, y0 + H)))[:, :, ::-1].copy(), "fixed", W / 2
    sc = max(W / im.width, H / im.height)            # blurred fill behind, picture fitted to the full width
    bg = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.BILINEAR)
    x0, y0 = (bg.width - W) // 2, (bg.height - H) // 2
    bg = bg.crop((x0, y0, x0 + W, y0 + H)).resize((W // 8, H // 8), Image.BILINEAR)
    bgc = cv2.GaussianBlur(np.asarray(bg), (0, 0), 3)
    bg = Image.fromarray(bgc).resize((W, H), Image.BILINEAR)
    bg = Image.fromarray((np.asarray(bg).astype(np.float32) * 0.5).astype(np.uint8))
    fw, fh = W, int(round(im.height * W / im.width))
    fg = im.resize((fw, fh), Image.LANCZOS)
    bg.paste(fg, (0, (H - fh) // 2))
    return np.asarray(bg)[:, :, ::-1].copy(), "fixed", W / 2


def frame_for(c, data, p, ci):
    import cv2
    global VIG
    a, mode, cx0 = data
    bh, bw = a.shape[:2]
    s = 1.0 + 0.085 * p                                    # one continuous slow push per picture
    k = H / bh * s
    if mode == "cover":
        d = (0.07 * bw) * (p - 0.5) * (1 if ci % 2 == 0 else -1)
        cx = cx0 + d
        half = W / 2 / k
        cx = min(max(cx, half), bw - half)
    else:
        cx = bw / 2 + (p - 0.5) * 14 * (1 if ci % 2 == 0 else -1)
    cy = bh / 2
    M = np.float32([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]])
    fr = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        VIG = (1 - 0.22 * np.clip(r - 0.4, 0, 1) ** 1.5).astype(np.float32)[:, :, None]
    f = (fr.astype(np.float32) - 128) * 1.06 + 128
    f[:, :, 2] *= 1.03; f[:, :, 0] *= 0.98              # light warmth
    return np.clip(f * VIG, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ captions / subtitles
def phrases(lines):
    out = []
    for c in lines:
        cur, chars = [], 0
        ws = c["words"]
        for k, w in enumerate(ws):
            cur.append(w); chars += len(w["text"]) + 1
            if k == len(ws) - 1 or chars > 36 or (re.search(r"[.?!…,:]$", w["text"]) and chars > 16):
                out.append({"t0": cur[0]["t0"], "t1": cur[-1]["t1"], "text": " ".join(x["text"] for x in cur)})
                cur, chars = [], 0
    for a, b in zip(out, out[1:]):
        if 0 < b["t0"] - a["t1"] < 0.5:
            a["t1"] = b["t0"]
    return out


def en_phrases(lines, en):
    out = []
    for c, txt in zip(lines, en):
        parts = [p for p in re.split(r"(?<=[.?!])\s+", txt.strip()) if p]
        chunks, cur = [], ""
        for p in parts:
            if cur and len(cur) + len(p) + 1 > 70:
                chunks.append(cur); cur = p
            else:
                cur = (cur + " " + p).strip()
        if cur:
            chunks.append(cur)
        tot = sum(len(x) for x in chunks); t = c["start_s"]
        for x in chunks:
            d = (c["end_s"] - c["start_s"]) * len(x) / tot
            out.append({"t0": t, "t1": t + d, "text": x}); t += d
    return out


def wrap2(s, width=40):
    if len(s) <= width:
        return s
    mid = len(s) // 2
    cut = min((m.start() for m in re.finditer(" ", s)), key=lambda i: abs(i - mid))
    return s[:cut] + "\n" + s[cut + 1:]


def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(path, phr, wrap=False):
    with open(path, "w", encoding="utf8") as f:
        for i, p in enumerate(phr, 1):
            f.write(f"{i}\n{srt_time(p['t0'])} --> {srt_time(p['t1'] + 0.05)}\n{wrap2(p['text']) if wrap else p['text']}\n\n")


def ass_t(t):
    cs = int(round(t * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_ass(work, phr, cues, V, chip, run_total):
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           f"Style: Cap,Noto Sans Tamil,58,&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,-1,0,0,0,100,100,0,0,1,5,2,2,70,70,{CAP_MARGIN_V},1",
           "Style: Honest,Noto Sans Tamil,32,&H00FFFFFF,&H00FFFFFF,&HAA0C0A0A,&HAA0C0A0A,-1,0,0,0,100,100,0,0,3,8,0,8,40,40,200,1",
           "Style: Chip,Noto Sans Tamil,40,&H00FFFFFF,&H00FFFFFF,&H00205AD0,&H00205AD0,-1,0,0,0,100,100,0,0,3,10,0,8,40,40,270,1"]
    ev = ["", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for p in phr:
        if p["t0"] < run_total:
            ev.append(f"Dialogue: 0,{ass_t(p['t0'] - 0.02)},{ass_t(min(run_total, p['t1'] + 0.05))},Cap,,0,0,0,,{p['text']}")
    for c in cues:
        if c["t0"] >= run_total:
            continue
        txt = HONESTY if c["kind"].startswith("flow") else (STANDIN if c["key"] in PLANS.STANDINS[V] else None)
        if txt:
            ev.append(f"Dialogue: 1,{ass_t(c['t0'])},{ass_t(min(c['t1'], run_total))},Honest,,0,0,0,,{txt}")
        if chip and c["row"] + 1 in chip[0]:
            ev.append(f"Dialogue: 1,{ass_t(c['t0'])},{ass_t(min(c['t1'], run_total))},Chip,,0,0,0,,{chip[1]}")
    os.makedirs(os.path.join(work, "fonts"), exist_ok=True)
    shutil.copy(FONT, os.path.join(work, "fonts", "NotoSansTamil-Bold.ttf"))
    open(os.path.join(work, "subs.ass"), "w", encoding="utf-8-sig").write(chr(10).join(hdr + ev) + chr(10))


def lufs(p):
    e = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


# ------------------------------------------------------------------ credits + plans doc
def commons_credits():
    out = {}
    for V in ("V1", "V2"):
        for l in open(os.path.join(PL, V + "_commons", "CREDITS.md"), encoding="utf8"):
            if not l.startswith("|"):
                continue
            c = [x.strip().strip("`") for x in l.strip().strip("|").split("|")]
            f = next((x for x in c if x.lower().endswith((".jpg", ".png", ".jpeg"))), None)
            if not f:
                continue
            page = next((x for x in c if x.startswith("http")), "")
            lic = next((x for x in c if re.match(r"^(CC|Public|PD)", x)), "")
            au = [x for x in c[2:] if x and x != f and x != page and x != lic and not re.search(r"\d+\s*x\s*\d+", x)]
            out[f] = dict(author=au[0] if au else "?", lic=lic, page=page)
    return out


def write_credits(slug, pics, folder):
    cr = commons_credits()
    lines = [f"Photo credits for {slug} (Wikimedia Commons). Paste into the description under 'Photos'.", ""]
    n = 0
    for ri, k, f, kind in pics:
        if kind == "commons":
            c = cr.get(os.path.basename(f), dict(author="?", lic="?", page=""))
            lines.append(f"Photo: {c['author']}, {c['lic']}, via Wikimedia Commons - {c['page']}"); n += 1
    if n == 0:
        lines.append("(no Commons photos in this Short)")
    lines += ["", "Other pictures are AI illustrations (Flow), labelled on screen. Voice is AI."]
    open(os.path.join(folder, "CREDITS.txt"), "w", encoding="utf8").write("\n".join(lines) + "\n")
    return n


def write_plans_doc():
    out = ["# Picture plans for the 7 two-minute Shorts (written by tools/viral200k_short_render.py --write-plans)", "",
           "One unique picture per cue; no picture appears twice in any Short, and none is shared between the 7 Shorts (checked by md5 of the files).",
           "Source type: Flow = AI picture (label 'ஓவியம் – கலைஞரின் கற்பனை' on screen); Commons = real photo with blurred-fill fit (credit in CREDITS.txt);",
           "Commons (stand-in) = real photo of a similar place, labelled 'மாதிரிப் படம்'.",
           "Avoided on purpose: V2 cue 038 (European castle), 061 (Gothic hall), 073 (Japanese sword), 074 (elephant faces east = the answer of the elephant Short),",
           "V1-001/004/085/086/126-lamp-reveal pictures in the wall Short, V1-109/110 (the seventh trace) and V1-125 (title page names the author) in the Meenakshi Shorts, V2 098 (the poet).",
           "Rows with more than one picture are cut at the sentence/comma nearest to the equal split; target 4-8 s per picture (checked at render time).", ""]
    for slug, s in PLANS.SHORTS.items():
        ta, en = md_rows(s["md"])
        cf = cue_files(s["V"])
        pl = PLANS.flat(slug)
        assert len(ta) == len(pl), (slug, len(ta), len(pl))
        n = sum(len(r) for r in pl)
        out += [f"## {slug}  ({s['md']}.md) - {len(ta)} rows, {n} pictures, {n} distinct", "", "| Row | English (start) | Picture key | File | Source |", "|---|---|---|---|---|"]
        for i, keys in enumerate(pl):
            for k in keys:
                e = cf[k]
                typ = "Flow (AI)" if e["kind"].startswith("flow") else ("Commons (stand-in)" if k in PLANS.STANDINS[s["V"]] else "Commons (real)")
                out.append(f"| {i + 1} | {en[i][:50]}... | {k} | {os.path.basename(e['file'])} | {typ} |")
        out.append("")
    open(os.path.join(PL, "SHORT_PICTURE_PLANS.md"), "w", encoding="utf8").write("\n".join(out) + "\n")
    print("wrote SHORT_PICTURE_PLANS.md")


# ------------------------------------------------------------------ main
def main():
    import cv2
    if "--write-plans" in sys.argv:
        for slug in PLANS.SHORTS:
            check_pictures(slug)
        write_plans_doc(); return
    slug = sys.argv[1]
    plan_only = "--plan" in sys.argv
    limit = float(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0.0
    s = PLANS.SHORTS[slug]; V = s["V"]
    proj = os.path.join(A, slug); work = os.path.join(proj, "work")
    os.makedirs(work, exist_ok=True)
    pics = check_pictures(slug)
    ta, en = md_rows(s["md"])
    assert len(ta) == len(PLANS.flat(slug)), "plan rows != md rows"
    nc = write_credits(slug, pics, proj)
    print(f"{slug}: {len(ta)} rows, {len(pics)} pictures, distinct files {len(pics)} (all 7 Shorts checked: no picture twice), {nc} Commons credits", flush=True)
    lines, audio, total = build_ledger(s["md"], ta)
    cues = build_cues(lines, total, pics)
    holds = [(c["key"], round(c["t1"] - c["t0"], 1)) for c in cues]
    print(f"narration {total:.1f} s ({total / 60:.2f} min); holds min {min(h for _, h in holds)} s, max {max(h for _, h in holds)} s, mean {total / len(cues):.1f} s", flush=True)
    long_h = [x for x in holds if x[1] > MAX_HOLD_S]
    if long_h and limit:
        print(f"WARNING (test only): holds > {MAX_HOLD_S:.0f} s: {long_h}", flush=True)
    elif long_h:
        raise SystemExit(f"STOP: picture held > {MAX_HOLD_S:.0f} s: {long_h}. Add a picture to that row in viral200k_short_plans.py")
    narr = os.path.join(proj, "narration.wav")
    write_wav(narr, audio)
    json.dump([{"k": c["k"], "text": c["text"], "start_s": round(c["start_s"], 3), "end_s": round(c["end_s"], 3)} for c in lines],
              open(os.path.join(proj, "ledger.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    json.dump([dict(c, t0=round(c["t0"], 2), t1=round(c["t1"], 2)) for c in cues], open(os.path.join(work, "shot_plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    phr = phrases(lines)
    write_srt(os.path.join(proj, slug + ".ta.srt"), phr)
    write_srt(os.path.join(proj, slug + ".en.srt"), en_phrases(lines, en), wrap=True)
    if plan_only:
        print("PLAN OK"); return
    run_total = min(total, limit) if limit else total
    write_ass(work, phr, cues, V, s["chip_rows"], run_total)
    nfr = int(round(run_total * FPS))
    vid = os.path.join(work, "video_test.mp4" if limit else "video_only.mp4")
    bounds = [int(round(c["t0"] * FPS)) for c in cues] + [int(round(total * FPS))]
    if not os.path.exists(vid):
        tmp = vid + ".tmp.mp4"
        pipe = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-g", "60", tmp], stdin=subprocess.PIPE)
        ci, cur, data = 0, -1, None
        for fi in range(nfr):
            while ci + 1 < len(cues) and fi >= bounds[ci + 1]:
                ci += 1
            if cur != ci:
                data = load_cue_image(cues[ci]); cur = ci
            p = min(1.0, max(0.0, (fi - bounds[ci]) / max(1, bounds[ci + 1] - bounds[ci])))
            fr = frame_for(cues[ci], data, p, ci)
            t = fi / FPS
            if t > run_total - 1.2:
                fr = (fr.astype(np.float32) * max(0, (run_total - t) / 1.2)).astype(np.uint8)
            pipe.stdin.write(fr.tobytes())
            if fi % 600 == 0:
                print(f"  frame {fi}/{nfr}", flush=True)
        pipe.stdin.close(); pipe.wait()
        assert pipe.returncode == 0
        os.replace(tmp, vid)
    bed = "music/drone_G.wav"
    gain = lufs(narr) - 17.0 - lufs(bed)
    final = os.path.join(proj, slug + ("_TEST.mp4" if limit else ".mp4"))
    ftmp = final + ".tmp.mp4"
    fc = (f"[1:a]volume={gain:.2f}dB,atrim=0:{run_total:.2f},afade=t=in:st=0:d=2,afade=t=out:st={max(0, run_total - 3):.2f}:d=3[bed];"
          f"[0:a]atrim=0:{run_total:.2f}[n];[n][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[am];"
          f"[am]aresample=48000,aformat=channel_layouts=stereo[a];[2:v]ass=subs.ass:fontsdir=fonts[v]")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", narr, "-stream_loop", "-1", "-i", os.path.join(ROOT, bed), "-i", vid,
           "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-shortest", ftmp]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=work)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    os.replace(ftmp, final)
    print("FINAL", final, flush=True)


if __name__ == "__main__":
    main()
