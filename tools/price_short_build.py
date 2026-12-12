# -*- coding: utf-8 -*-
r"""Ascension Part 1 SHORT renderer (9:16, 1080x1920). One Flow still per spoken line, taken from the matching LONG video's Flow folder and
panned/zoomed to 9:16. Same voice cache, captions (ASS/libass), honesty label and drone bed as the long renderer. No channel intro.

    .venv\Scripts\python tools\ascension_short.py thiruvannamalai-part1-short-1 [--limit N]
"""
import json, os, re, subprocess, sys
import ascension_render as R          # same folder; main() is not run on import
import cv2
import numpy as np
from PIL import Image

SLUG = "sabarimala-price-short"
LIMIT = float(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0.0
PROJ = r"D:\Claude Project\Ayyappan\sabarimala-price-short"
WORK = os.path.join(PROJ, "work"); os.makedirs(WORK, exist_ok=True); os.makedirs(os.path.join(PROJ, "voice"), exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, R.SR
KEYS = ["price_c01_hook","price_c02_hold_number","price_c03_who_says","price_c04_rewind_booklet","price_c05_booklet_1976","price_c06_pilgrim_1970s","price_c07_princeton_library","price_c08_printed_page","price_c09_page_closeup_figure","price_c10_thulabharam_chain","price_c11_thulabharam_scale","price_c12_news_today","price_c13_big_jump","price_c14_but_no","price_c15_question_sanctum","price_c16_modest_offerings","price_c17_remember","price_c18_petals_falling","price_c19_reveal_flowers","price_c20_625x","price_c21_saranam","price_c22_family_comment","price_c23_subscribe"]
PICS = list(range(1, 24))
CHIP_CUES = {4, 5, 7, 8, 9}      # AI-recreation honesty chip (1-based cue numbers)


def pic(n):
    p = os.path.join(PROJ, "flow", KEYS[n - 1] + ".png")
    if not os.path.exists(p):
        raise SystemExit("STOP: missing " + p)
    return p


def ledger():
    man = json.load(open(os.path.join(R.VT, "manifests", SLUG + ".json"), encoding="utf8"))
    cues, parts, t = [], [], 0.0
    for i, m in enumerate(man):
        p = os.path.join(R.VT, "omni_cache", m["hash"] + ".wav")
        if not os.path.exists(p):
            raise SystemExit(f"STOP: line not voiced yet: {m['text'][:40]}")
        a = R.read_wav(p)
        h = SR // 100
        rms = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12)
        idx = np.where(20 * np.log10(rms) > -45)[0]
        a = a[max(0, idx[0] * h - int(0.05 * SR)): min(len(a), (idx[-1] + 1) * h + int(0.08 * SR))]
        gap = 0.25 if i == 0 else 0.30
        parts.append(np.zeros(int(gap * SR), np.float32)); t += gap
        dur = len(a) / SR
        ws = m["text"].split()
        wt = np.array([len(w) + (4 if re.search(r"[.?!,:]$", w) else 0) for w in ws], float)
        edges = t + np.concatenate([[0], np.cumsum(wt) / wt.sum()]) * dur
        cues.append({"text": m["text"], "start_s": t, "end_s": t + dur,
                     "words": [{"text": w, "t0": float(edges[k]), "t1": float(edges[k + 1])} for k, w in enumerate(ws)]})
        parts.append(a); t += dur
    parts.append(np.zeros(int(1.2 * SR), np.float32)); t += 1.2
    return cues, np.concatenate(parts), t


def canvas(path):
    cw, ch = 1112, 1978                                   # 16:9-ish source scaled to cover a 1.03x taller canvas
    im = Image.open(path).convert("RGB")
    sc = max(cw / im.width, ch / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    x0, y0 = (im.width - cw) // 2, (im.height - ch) // 2
    a = np.asarray(im.crop((x0, y0, x0 + cw, y0 + ch))).astype(np.float32)
    a = np.clip((a - 128) * 1.05 + 128, 0, 255).astype(np.uint8)
    return a[:, :, ::-1].copy()



from PIL import ImageDraw, ImageFont
_F = {}
def _font(sz):
    if sz not in _F:
        _F[sz] = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", sz)
    return _F[sz]
def _ease(x):
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def _fmt(v):
    v = int(round(v)); return "₹" + f"{v:,}"
GOLD, SAFF, DARK = (255, 200, 60), (255, 140, 30), (14, 10, 6)
def _pill(d, cx, cy, text, sz, fg=GOLD, bg=DARK, alpha=225, pad=26):
    f = _font(sz); tw = d.textlength(text, font=f)
    box = (cx - tw / 2 - pad, cy - sz * 0.75, cx + tw / 2 + pad, cy + sz * 0.75)
    d.rounded_rectangle(box, radius=int(sz * 0.6), fill=bg + (alpha,), outline=SAFF + (255,), width=4)
    d.text((cx, cy), text, font=f, fill=fg + (255,), anchor="mm")
def overlay(fr, cue_no, tr):
    """fr = BGR frame; tr = seconds since cue start. Price counters/chips (replaces HyperFrames inserts)."""
    if cue_no not in (10, 12, 13, 16, 19, 20):
        return fr
    im = Image.fromarray(fr[:, :, ::-1]).convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    cx, cy = 540, 1350
    if cue_no == 10:
        _pill(d, cx, cy, _fmt(10), 110); _pill(d, cx, cy - 140, "1976", 54, fg=(255, 255, 255))
    elif cue_no == 12:
        v = 10 + (625 - 10) * _ease((tr - 0.3) / 3.0)
        _pill(d, cx, cy, _fmt(v), 110); _pill(d, cx, cy - 140, "Nov 2026", 54, fg=(255, 255, 255))
    elif cue_no == 13:
        _pill(d, cx, cy, _fmt(625), 110)
        b = _ease(tr / 0.5); sz = int(70 + 40 * b + (12 if 0.5 < tr < 0.8 else 0))
        _pill(d, cx, cy - 170, "62.5×", sz, fg=(255, 255, 255))
        if tr > 1.5: _pill(d, cx + 330, cy - 170, "?", 90, fg=(255, 255, 255))
    elif cue_no == 16:
        for k, t in enumerate(["Neyyabhishekam ₹10", "7 Appam ₹45", "Aravana tin ₹100"]):
            if tr > 0.5 + 0.8 * k:
                a = _ease((tr - 0.5 - 0.8 * k) / 0.3)
                _pill(d, cx, 1180 + 125 * k, t, 52, alpha=int(225 * a), fg=tuple(int(c * a + 40 * (1 - a)) for c in GOLD))
    elif cue_no == 19:
        v = 20 + (12500 - 20) * _ease((tr - 1.2) / 2.5) if tr > 1.2 else 20
        _pill(d, cx, cy, _fmt(v), 110); _pill(d, cx, cy - 140, "Pushpabhishekam", 48, fg=(255, 255, 255))
    elif cue_no == 20:
        v = 20 + (12500 - 20) * _ease(tr / 3.5)
        _pill(d, cx, cy, _fmt(v), 110)
        if tr > 3.6:
            b = _ease((tr - 3.6) / 0.25); sz = int(90 + 70 * b)
            _pill(d, cx, cy - 190, "625×", sz, fg=(255, 255, 255))
            _pill(d, cx, cy + 150, "Pushpabhishekam, 1976 → today", 40, fg=(255, 255, 255))
    out = Image.alpha_composite(im, ov).convert("RGB")
    return np.asarray(out)[:, :, ::-1].copy()

def frame(can, p, k):
    """Slow push-in on a vertical picture, small sideways drift alternating per shot."""
    ch, cw = can.shape[:2]
    s = 1.0 + 0.08 * p
    vh = ch / s / 1.03
    vw = vh * 1080 / 1920
    cx = cw / 2 + ((p - 0.5) * 30 if k % 2 == 0 else (0.5 - p) * 30)
    x0 = min(max(cx - vw / 2, 0), cw - vw)
    y0 = (ch - vh) / 2
    sc = 1920 / vh
    M = np.float32([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]])
    return cv2.warpAffine(can, M, (W, H), flags=cv2.INTER_LINEAR)


def write_ass(phr, total, cues=()):
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Cap,Noto Sans Tamil,56,&H00FFFFFF,&H00FFFFFF,&HD00C0A0A,&HD00C0A0A,-1,0,0,0,100,100,0,0,3,14,0,2,70,70,330,1",
           "Style: Honest,Noto Sans Tamil,32,&H00FFFFFF,&H00FFFFFF,&HAA0C0A0A,&HAA0C0A0A,-1,0,0,0,100,100,0,0,3,8,0,8,40,40,150,1"]
    ev = ["", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for p in phr:
        if p["t0"] < total:
            ev.append(f"Dialogue: 0,{R.ass_t(max(0, p['t0'] - 0.02))},{R.ass_t(min(total, p['t1'] + 0.05))},Cap,,0,0,0,,{p['text']}")
    for i in sorted(CHIP_CUES):
        c = cues[i - 1]
        if c["start_s"] < total:
            ev.append(f"Dialogue: 0,{R.ass_t(max(0, c['start_s'] - 0.15))},{R.ass_t(min(total, c['end_s'] + 0.1))},Honest,,0,0,0,,விளக்கப்படம் – AI மறுஉருவாக்கம்")
    os.makedirs(os.path.join(WORK, "fonts"), exist_ok=True)
    import shutil
    shutil.copy(R.FONT, os.path.join(WORK, "fonts", "NotoSansTamil-Bold.ttf"))
    open(os.path.join(WORK, "subs.ass"), "w", encoding="utf-8-sig").write(chr(10).join(hdr + ev) + chr(10))


def phrases(cues):
    out = []
    for c in cues:
        cur, chars = [], 0
        ws = c["words"]
        for k, w in enumerate(ws):
            if cur and chars + len(w["text"]) > 24:
                out.append({"t0": cur[0]["t0"], "t1": cur[-1]["t1"], "text": " ".join(x["text"] for x in cur)})
                cur, chars = [], 0
            cur.append(w); chars += len(w["text"]) + 1
            if k == len(ws) - 1 or chars > 26 or (re.search(r"[.?!…,:]$", w["text"]) and chars > 12):
                out.append({"t0": cur[0]["t0"], "t1": cur[-1]["t1"], "text": " ".join(x["text"] for x in cur)})
                cur, chars = [], 0
    for a, b in zip(out, out[1:]):
        if 0 < b["t0"] - a["t1"] < 0.5:
            a["t1"] = b["t0"]
    return out


def main():
    cues, audio, total = ledger()
    assert len(cues) == len(PICS), (len(cues), len(PICS))
    narr = os.path.join(PROJ, "voice", "narration.wav")
    R.write_wav(narr, audio)
    run_total = min(total, LIMIT) if LIMIT else total
    print(f"{len(cues)} cues, {total:.1f} s, one picture per line", flush=True)
    phr = phrases(cues)
    with open(os.path.join(PROJ, SLUG + ".ta.srt"), "w", encoding="utf8") as f:
        for i, p in enumerate(phr, 1):
            f.write(f"{i}\n{R.srt_time(p['t0'])} --> {R.srt_time(p['t1'] + 0.05)}\n{p['text']}\n\n")
    en = [l.strip() for l in open(os.path.join(PROJ, "EN.md"), encoding="utf8").read().split("---")[0].splitlines() if l.strip() and not l.startswith("#")]
    assert len(en) == len(cues), (len(en), len(cues))
    with open(os.path.join(PROJ, SLUG + ".en.srt"), "w", encoding="utf8") as f:
        for i, (c, line) in enumerate(zip(cues, en), 1):
            f.write(f"{i}\n{R.srt_time(c['start_s'])} --> {R.srt_time(c['end_s'] + 0.1)}\n{line}\n\n")
    write_ass(phr, run_total, cues)
    starts = [0.0] + [c["start_s"] - 0.15 for c in cues[1:]] + [total]
    nfr = int(round(run_total * FPS))
    out = os.path.join(WORK, "video_only.mp4"); tmp = out + ".tmp.mp4"
    pipe = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    si, can = -1, None
    for fi in range(nfr):
        t = fi / FPS
        while si + 1 < len(cues) and t >= starts[si + 1] - 1e-6:
            si += 1
            can = canvas(pic(PICS[si]))
        p = min(1, max(0, (t - starts[si]) / max(0.1, starts[si + 1] - starts[si])))
        fr = frame(can, p, si)
        fr = overlay(fr, si + 1, t - cues[si]["start_s"])
        if t > run_total - 1.0:
            fr = (fr.astype(np.float32) * max(0, run_total - t)).astype(np.uint8)
        pipe.stdin.write(fr.tobytes())
    pipe.stdin.close(); pipe.wait()
    assert pipe.returncode == 0
    os.replace(tmp, out)
    bed = "music/drone_G.wav"
    gain = R.lufs(narr) - 17.0 - R.lufs(bed)
    final = os.path.join(PROJ, SLUG + (".mp4" if not LIMIT else "_TEST.mp4")); ftmp = final + ".tmp.mp4"
    fc = (f"[1:a]volume={gain:.2f}dB,atrim=0:{run_total:.2f},afade=t=in:st=0:d=1,afade=t=out:st={max(0, run_total - 2.5):.2f}:d=2.5[bed];"
          f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", narr, "-stream_loop", "-1", "-i", os.path.join(R.ROOT, bed), "-i", out, "-filter_complex", fc,
                        "-vf", "ass=subs.ass:fontsdir=fonts", "-map", "2:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-t", f"{run_total:.2f}", ftmp], capture_output=True, text=True, cwd=WORK)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    os.replace(ftmp, final)
    print("FINAL", final, flush=True)


if __name__ == "__main__":
    main()
