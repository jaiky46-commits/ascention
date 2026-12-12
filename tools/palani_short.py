# -*- coding: utf-8 -*-
r"""Palani Part 1 SHORTS renderer (9:16, 1080x1920, poster layout): picture window over a blurred fill, bold Tamil captions in the clean band
under the picture, AI-art chip on every Flow still.  Voice = male OmniVoice cache (never regenerated here), captions timed from the real
line audio (line start/end exact; words anchored on the measured pauses at punctuation, else proportional).  No picture is used twice
in a Short or across the 4 Shorts (the script stops if it is).  Pictures = the long video's Flow folder (cropped 9:16).

    .venv\Scripts\python tools\palani_short.py palani-part1-short-1 --check      plan + duplicate check only
    .venv\Scripts\python tools\palani_short.py palani-part1-short-1 --limit 12    12 s layout test (written as _TEST.mp4)
    .venv\Scripts\python tools\palani_short.py palani-part1-short-1                full render
    .venv\Scripts\python tools\palani_short.py palani-part1-short-1 --frames 0,5,20   dump poster frames (no render) to work\
"""
import glob, json, os, re, shutil, subprocess, sys, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")
import cv2
import numpy as np

SLUG = sys.argv[1]
LIMIT = float(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0.0
A = r"D:\Claude Project\Ascension"
VT = r"D:\Claude Project\VoiceTest"
PROJ = os.path.join(A, SLUG)
LONG = os.path.join(A, "palani-part1", "Flow")
WORK = os.path.join(PROJ, "work")
os.makedirs(WORK, exist_ok=True); os.makedirs(os.path.join(PROJ, "voice"), exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 24000
FG_Y, FG_H = 120, 1120                    # picture window on screen
DIS = 4                                   # quick dissolve frames between hard cuts
HONESTY = "ஓவியம் – கலைஞரின் கற்பனை"

# ---- picture plan v3 (~90 s Shorts): per spoken line one picture, or 2 for long lines.  Keys: 8-hex = Flow file hash, "TH:xxxxxxxx" = AI art from
# palani-part1\Thumbnail, "C:06_009" = licensed Commons photo (no AI chip).  Values are (key, window centre fx 0..1).
PICS = {
    "palani-part1-short-1": [
        [("bb5386b0", .50)], [("7b587406", .42)], [("18d6a630", .50)],
        [("f43ca090", .55), ("1a45a00a", .50)], [("d2c59401", .50)], [("a3c7e7bc", .45), ("63919bf6", .45)],
        [("d965171d", .50)], [("4905ccaf", .50)], [("03f17bce", .60)], [("61afe174", .55)],
        [("b4e561cd", .50)], [("9e7f6ebd", .50), ("08a62367", .50)], [("2cd3f91e", .50)], [("38ca1492", .50)],
        [("0aac56b3", .50)], [("2d94f8f3", .50)], [("98ef3d1a", .50)], [("190ee743", .50)]],
    "palani-part1-short-2": [
        [("TH:5442615f", .50)], [("42ca9b67", .50)], [("67f2a91f", .60)], [("5df514ec", .65)],
        [("87042f80", .50), ("06c3e977", .50)], [("07458cbb", .55)], [("55605b78", .55)], [("7e49c7bb", .45)],
        [("d8e5cda2", .60)], [("TH:f5ef0b5a", .50)], [("e839cded", .50)], [("1109a1c3", .50)], [("697745c3", .55)],
        [("075de29b", .50)], [("e33c7de1", .55), ("761a980b", .50)], [("13189f56", .50)], [("25ad482e", .50)], [("b75e157b", .50)]],
    "palani-part1-short-3": [
        [("09715040", .50)], [("5df73fe3", .50)], [("dda741aa", .50)], [("225f5650", .60)],
        [("15d02960", .50), ("0fd9b4b5", .50)], [("cacbfae3", .60)], [("067f2cf8", .50)], [("9861e7fd", .60)],
        [("859c226b", .50)], [("167ee3d8", .50), ("27c1a012", .45)], [("f61c8ce5", .40)],
        [("31b9be61", .50), ("C:08_023", .50)], [("41a11241", .50), ("C:06_009", .50)], [("9cc975c2", .40), ("fc760687", .50)],
        [("7baebd23", .55), ("06abca0c", .50)], [("c79f433c", .50)], [("6b1d233b", .50)]],
    "palani-part1-short-4": [
        [("da118d3b", .50)], [("8fb89eee", .50)], [("450f5e01", .50)], [("a195ae5e", .50)],
        [("3747e805", .50), ("ba22d89a", .50)], [("19cfe2cc", .50)], [("26d29de9", .50), ("286ce3f4", .50)],
        [("f0c3f9fc", .35)], [("de24992e", .50)], [("d4cb6978", .50)], [("3e060d66", .55)],
        [("cb6216ac", .50), ("364f0888", .50)], [("05b136a7", .55)], [("d132597e", .50)], [("e1ce5d51", .60)],
        [("8767a773", .55)], [("470270b2", .50)], [("58591a06", .50)]],
}
# ---- English subtitle track (English only, no dub): one list of sentences per spoken line (sentence count = Tamil sentence count)
CTA = ["To keep learning temple stories like this, subscribe to our channel right now!"]
FULL = ["The full answer is in the linked long video!", "Do watch it!"]
EN = {
    "palani-part1-short-1": [
        ["Every god wears a crown.", "But at Palani, Murugan is an ascetic!"],
        ["There is no spear here.", "No peacock.", "No royal finery.", "Only a staff in his hand!"],
        ["Why does this god have no adornment at all?"],
        ["This is a traditional story.", "One day, Narada brought Shiva a rare fruit of wisdom."],
        ["Shiva said: \"The fruit goes to whoever circles the world three times!\""],
        ["At once Murugan mounted his peacock and flew across the whole world - mountains, seas, forests."],
        ["But Ganesha simply circled his own parents three times."],
        ["\"They are my world!\"", "he said."],
        ["One circled the world.", "The other saw the whole world in his parents!"],
        ["When Murugan came back, the fruit was already in Ganesha's hand!"],
        ["Humiliation!", "Anger!", "He threw off every ornament."],
        ["Taking only a staff, he came and stood on a hill called Sivagiri, in the south."],
        ["That is Palani!", "That \"Pazham nee\" (you are the fruit) became \"Palani\" is a folk explanation."],
        ["Researchers have not confirmed it."],
        ["But... they say the idol there is not made of stone!"],
        ["What is it made of?", "Who made it?", "In which era did that siddhar live?"],
        FULL, CTA],
    "palani-part1-short-2": [
        ["What happens if a demon carries two mountains on his shoulders?"],
        ["They say Palani's kavadi tradition was born right here!"],
        ["This is a traditional story.", "Sage Agastya said to Idumban:"],
        ["\"Bring two mountains, Sivagiri and Shaktigiri, from Kailash to the south!\""],
        ["Idumban carried them as a kavadi - one mountain on one side, another on the other."],
        ["He walked a long way.", "He grew tired.", "At one spot he set the mountains down."],
        ["He tried to lift them again.", "He could not!"],
        ["He climbed up to look.", "A boy stood there with a staff."],
        ["\"Who are you?\"", "\"Get down!\"", "said Idumban."],
        ["But... the boy did not come down!", "Idumban went to fight.", "He lost!"],
        ["This is the story.", "But that story lives on today as a practice!"],
        ["Forty-eight days of fasting.", "Walking barefoot.", "A kavadi on the shoulder."],
        ["Holy water in the theertha kavadi.", "Sacred milk for the abhishekam in the milk kavadi."],
        ["At Thaipusam, lakhs of people walk towards this hill!"],
        ["Every kavadi is a vow.", "The load of the defeated demon rests today on lakhs of shoulders!"],
        ["Who is that boy?", "What did the defeated Idumban feel?"],
        FULL, CTA],
    "palani-part1-short-3": [
        ["Can one siddhar have lived in three different eras?"],
        ["Tradition says Bogar made the Palani idol."],
        ["But ask about his era, and three answers come!"],
        ["One tradition says: he was born five thousand years ago!"],
        ["Another tradition: in 211 CE he was at Kataragama!"],
        ["One researcher says: the sixteenth century!"],
        ["Five thousand years.", "Two hundred years.", "The sixteenth century."],
        ["These three cannot fit one man!"],
        ["But... in the south-west corner of the Palani temple, Bogar has his own shrine!"],
        ["Temple tradition says a tunnel runs from there into a cave inside the hill."],
        ["Devotees believe he still meditates in that cave."],
        ["This is belief, not proof.", "But the name of no king appears as the one who installed the main idol!"],
        ["Many books exist in Bogar's name.", "But even scholars do not know whether he wrote them all!"],
        ["Stories also say he was a disciple of Kalangi Nathar, born in Vaigavur.", "No inscription confirms this!"],
        ["All that comes down is just a siddhar's name!", "Was that Bogar one individual, or a lineage of siddhars?"],
        FULL, CTA],
    "palani-part1-short-4": [
        ["A statue made of nine poisonous substances.", "Does what is poured over it become medicine?"],
        ["That is what they believe at Palani!"],
        ["The name of this composition is Navapashanam."],
        ["Nava means nine.", "Pashanam means a poisonous mineral."],
        ["The Siddha medicine tradition says: mixed in the right proportion, all nine turn into a medicine!"],
        ["This is a traditional belief.", "It is not medical advice.", "Nobody should try it on their own!"],
        ["This temple has four pujas every day.", "Vila puja, Ucchikalam, Sayaratchai, Rakkalam."],
        ["For centuries they have touched this idol every day.", "They bathe it."],
        ["At night, before the temple closes, sandalwood paste is applied on the idol's head."],
        ["That sandalwood stays on the idol all night."],
        ["In the morning it is taken off and given as prasad, called Rakkala sandalwood!"],
        ["It is believed to have a special power.", "Science has not proved this."],
        ["But... if this is done for centuries, won't the idol wear away?"],
        ["The priests say: no wear is visible!"],
        ["Tradition says the idol was installed by a siddhar named Bogar."],
        ["Ask which era he belonged to, and three different answers come!"],
        FULL, CTA],
}


def is_ai(key):
    return not key.startswith("C:")


def pic_path(key):
    if key.startswith("TH:"):
        fs = glob.glob(os.path.join(A, "palani-part1", "Thumbnail", f"*_{key[3:]}.jpg"))
    elif key.startswith("C:"):
        fs = glob.glob(os.path.join(A, "palani-part1", "commons", "*", f"{key[2:]}_*.jpg"))
    else:
        fs = glob.glob(os.path.join(LONG, f"*_{key}.jpg"))
    if len(fs) != 1:
        raise SystemExit(f"STOP: picture {key} not found (or ambiguous)")
    return fs[0]


# ------------------------------------------------------------------ audio / ledger
def read_wav(p):
    with wave.open(p) as w:
        n, ch = w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        assert w.getframerate() == SR, p
    return a.reshape(-1, ch).mean(1) if ch > 1 else a


def write_wav(p, a):
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


NOBREAK = ("கி.பி.", "கி.மு.")


def is_break(w, last=False):
    s = w.rstrip('"”’\'')
    return (not last) and s.endswith((".", "?", "!", ",", ":", "…")) and s not in NOBREAK


def is_sent_end(w):
    s = w.rstrip('"”’\'')
    return s.endswith((".", "?", "!")) and not s.endswith("...") and s not in NOBREAK


def word_times(text, a, t0):
    """a = trimmed line audio, t0 = its start on the global clock -> [(word, start, end)] using measured pauses at punctuation when they agree."""
    ws = text.split()
    dur = len(a) / SR
    h = SR // 100
    rms = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(rms)
    quiet = db < -40
    gaps, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            if j - i >= 9 and i > 15 and j < len(quiet) - 15:      # >= 90 ms, not at the edges
                gaps.append((i / 100, j / 100))
            i = j
        else:
            i += 1
    brk = [k for k, w in enumerate(ws[:-1]) if is_break(w)]
    L = np.array([len(w) for w in ws], float)

    def prop(i0, i1, s, e):
        c = np.concatenate([[0], np.cumsum(L[i0:i1])]) / L[i0:i1].sum()
        return [(ws[i0 + k], t0 + s + (e - s) * c[k], t0 + s + (e - s) * c[k + 1]) for k in range(i1 - i0)]

    if brk and len(gaps) >= len(brk):
        pick = sorted(sorted(gaps, key=lambda g: g[0] - g[1])[:len(brk)])          # the longest gaps, in time order
        bounds = [0.0] + [x for g in pick for x in g] + [dur]
        groups = [(0 if k == 0 else brk[k - 1] + 1, brk[k] + 1 if k < len(brk) else len(ws)) for k in range(len(brk) + 1)]
        spans = [(bounds[2 * k], bounds[2 * k + 1]) for k in range(len(brk) + 1)]
        ok = True
        for (g0, g1), (s, e) in zip(groups, spans):                                   # sanity: the anchored share must be close to the char share
            exp = L[g0:g1].sum() / L.sum() * dur
            if e - s < 0.5 * exp or e - s > 1.8 * exp + 0.3:
                ok = False
        if ok:
            out = []
            for (g0, g1), (s, e) in zip(groups, spans):
                out += prop(g0, g1, s, e)
            return out, True
    return prop(0, len(ws), 0.0, dur), False


def ledger():
    man = json.load(open(os.path.join(VT, "manifests", SLUG + ".json"), encoding="utf8"))
    raw = [l.strip() for l in open(os.path.join(PROJ, "NARRATION.md"), encoding="utf8").read().splitlines()[1:] if l.strip()]
    nq = lambda x: x.replace('"', "").strip()
    assert [nq(m["text"]) for m in man] == [nq(r) for r in raw], "manifest and NARRATION.md differ (beyond quote marks)"
    cues, parts, t = [], [], 0.0
    for i, m in enumerate(man):
        p = os.path.join(VT, "omni_cache", m["hash"] + ".wav")
        if not os.path.exists(p):
            raise SystemExit(f"STOP: line not voiced yet: {m['text'][:40]}")
        a = read_wav(p)
        h = SR // 100
        rms = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12)
        idx = np.where(20 * np.log10(rms) > -45)[0]
        a = a[max(0, idx[0] * h - int(0.05 * SR)): min(len(a), (idx[-1] + 1) * h + int(0.08 * SR))]
        gap = 0.25 if i == 0 else (0.80 if raw[i].startswith(("ஆனால்", "முழு விடை", "இது போன்ற")) else 0.60)
        parts.append(np.zeros(int(gap * SR), np.float32)); t += gap
        words, anchored = word_times(raw[i].replace("இஇலட்", "இலட்"), a, t)
        cues.append({"text": raw[i], "start_s": t, "end_s": t + len(a) / SR, "words": words, "anchored": anchored})
        parts.append(a); t += len(a) / SR
    parts.append(np.zeros(int(1.2 * SR), np.float32)); t += 1.2
    return cues, np.concatenate(parts), t


# ------------------------------------------------------------------ captions
def ass_t(t):
    cs = int(round(t * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def phrases(cues):
    out = []
    for c in cues:
        cur, chars = [], 0
        ws = c["words"]
        for k, (w, s, e) in enumerate(ws):
            cur.append((w, s, e)); chars += len(w) + 1
            if k == len(ws) - 1 or chars > 30 or (is_break(w) and chars > 12):
                out.append({"t0": cur[0][1], "t1": cur[-1][2], "text": " ".join(x[0] for x in cur)})
                cur, chars = [], 0
    for a, b in zip(out, out[1:]):
        if 0 < b["t0"] - a["t1"] < 0.5:
            a["t1"] = b["t0"]
    return out


def write_ass(phr, chips, total):
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Cap,Noto Sans Tamil,70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,6,2,2,70,70,370,1",
           "Style: Tag,Noto Sans Tamil,36,&H00F5E9D8,&H00F5E9D8,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,3,0,8,40,40,60,1"]
    ev = ["", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for k, p in enumerate(phr):
        if p["t0"] < total:
            a = max(0, p["t0"] - 0.03)
            b = min(total, p["t1"] + 0.06)
            if k + 1 < len(phr):
                b = min(b, phr[k + 1]["t0"] - 0.03)                      # never two captions on screen at once
            if k > 0:
                a = max(a, min(phr[k - 1]["t1"] + 0.06, p["t0"] - 0.03))
            ev.append(f"Dialogue: 1,{ass_t(a)},{ass_t(max(b, a + 0.1))},Cap,,0,0,0,,{p['text']}")
    for t0, t1 in chips:
        if t0 < total:
            ev.append(f"Dialogue: 2,{ass_t(t0)},{ass_t(min(total, t1))},Tag,,0,0,0,,{HONESTY}")
    os.makedirs(os.path.join(WORK, "fonts"), exist_ok=True)
    shutil.copy("fonts/NotoSansTamil-Bold.ttf", os.path.join(WORK, "fonts", "NotoSansTamil-Bold.ttf"))
    open(os.path.join(WORK, "subs.ass"), "w", encoding="utf-8-sig").write(chr(10).join(hdr + ev) + chr(10))


def sentences_of(cue):
    """Tamil sentence spans [(t0, t1)] of one line, from the word times."""
    out, s0 = [], cue["words"][0][1]
    for k, (w, s, e) in enumerate(cue["words"]):
        if is_sent_end(w) or k == len(cue["words"]) - 1:
            out.append((s0, e))
            if k + 1 < len(cue["words"]):
                s0 = cue["words"][k + 1][1]
    return out


def en_entries(cues):
    ent, warn = [], []
    for c, sents in zip(cues, EN[SLUG]):
        sp = sentences_of(c)
        if len(sp) == len(sents):
            for (a, b), s in zip(sp, sents):
                ent.append((a, b, s))
        else:
            warn.append((c["text"][:20], len(sp), len(sents)))
            tot = sum(len(s) for s in sents); a0, b0 = c["start_s"], c["end_s"]; cum = 0
            for s in sents:
                ent.append((a0 + (b0 - a0) * cum / tot, a0 + (b0 - a0) * (cum + len(s)) / tot, s)); cum += len(s)
    for k in range(len(ent) - 1):                                  # close small gaps, never overlap
        a, b, s = ent[k]
        ent[k] = (a, min(max(b + 0.05, a + 0.3), ent[k + 1][0] - 0.01) if ent[k + 1][0] > a else b, s)
    return ent, warn


# ------------------------------------------------------------------ pictures
_cache = {}


def load(idx):
    if idx not in _cache:
        im = cv2.imdecode(np.fromfile(pic_path(idx), np.uint8), cv2.IMREAD_COLOR)
        h, w = im.shape[:2]
        if abs(w / h - 1376 / 768) > 0.01:                               # photos: centre-crop to the Flow aspect
            nw = int(h * 1376 / 768)
            if nw <= w:
                x0 = (w - nw) // 2; im = im[:, x0:x0 + nw]
            else:
                nh = int(w * 768 / 1376); y0 = (h - nh) // 2; im = im[y0:y0 + nh]
        if im.shape[:2] != (768, 1376):
            im = cv2.resize(im, (1376, 768), interpolation=cv2.INTER_AREA if im.shape[1] > 1376 else cv2.INTER_CUBIC)
        if is_ai(idx):
            m = np.zeros(im.shape[:2], np.uint8); m[640:702, 1248:1310] = 255      # Flow sparkle mark, bottom right
            im = cv2.inpaint(im, m, 6, cv2.INPAINT_TELEA)
        blur = cv2.GaussianBlur(im, (0, 0), 1.1)
        _cache[idx] = cv2.addWeighted(im, 1.35 if is_ai(idx) else 1.15, blur, -0.35 if is_ai(idx) else -0.15, 0)
    return _cache[idx]


_a = np.ones(FG_H, np.float32); _r = np.linspace(0, 1, 40, dtype=np.float32); _a[:40], _a[-40:] = _r, _r[::-1]
ALPHA = _a[:, None, None]
_yy = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
SHADE = (0.50 - 0.12 * np.abs(_yy))[:, :, None]


def shot_frames(idx, fx0, fx1, count):
    b = load(idx)
    bh, bw = b.shape[:2]
    cw = bh * W / H
    x0 = int(min(max(fx0 * bw - cw / 2, 0), bw - cw))
    fill = cv2.resize(b[:, x0:x0 + int(cw)], (W // 20, H // 20), interpolation=cv2.INTER_AREA)
    fill = cv2.GaussianBlur(cv2.resize(fill, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 18).astype(np.float32) * SHADE
    for i in range(count):
        t = i / max(1, count - 1)
        wh = bh / (1.0 + 0.08 * t)
        ww = wh * W / FG_H
        cx = min(max((fx0 + (fx1 - fx0) * t) * bw, ww / 2), bw - ww / 2)
        k = FG_H / wh
        M = np.float32([[k, 0, W / 2 - k * cx], [0, k, FG_H / 2 - k * bh / 2]])
        fg = cv2.warpAffine(b, M, (W, FG_H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        out = fill.copy()
        out[FG_Y:FG_Y + FG_H] = out[FG_Y:FG_Y + FG_H] * (1 - ALPHA) + fg * ALPHA
        yield np.clip(out, 0, 255).astype(np.uint8)


def timeline(cues):
    """[(t0, t1, key, fx, fx2)] - the plan's pictures for each line (1, or 2 for long lines), each cut on a word start."""
    plan = PICS[SLUG]
    assert len(plan) == len(cues), (len(plan), len(cues))
    tl, sw = [], 0
    for ci, (c, use) in enumerate(zip(cues, plan)):
        dur = c["end_s"] - c["start_s"]
        a = 0.0 if ci == 0 else c["start_s"] - 0.12                       # the picture changes just before the line starts
        b = c["end_s"] + (0.12 if ci < len(cues) - 1 else 1.2)
        cuts = [a]
        for j in range(1, len(use)):
            want = c["start_s"] + dur * j / len(use)
            cuts.append(min((w[1] for w in c["words"][1:]), key=lambda s: abs(s - want)))
        cuts.append(b)
        for (idx, fx), t0, t1 in zip(use, cuts, cuts[1:]):
            d = 1 if sw % 2 == 0 else -1; sw += 1
            tl.append((t0, t1, idx, fx, fx + 0.07 * d))
    for k in range(len(tl) - 1):                                          # shots tile the clock exactly: each ends where the next starts
        tl[k] = (tl[k][0], tl[k + 1][0]) + tl[k][2:]
    return tl


def all_used():
    return {s: [i for line in p for i, _ in line] for s, p in PICS.items()}


def main():
    used = all_used()
    flat = [i for v in used.values() for i in v]
    dup = sorted({i for i in flat if flat.count(i) > 1})
    if dup:
        raise SystemExit(f"STOP: picture(s) used more than once across the 4 Shorts: {dup}")
    cues, audio, total = ledger()
    tl = timeline(cues)
    n_used = len(tl)
    print(f"{SLUG}: {len(cues)} lines, {total:.2f} s, {n_used} pictures shown, longest hold {max(t1 - t0 for t0, t1, *_ in tl):.1f} s; "
          f"all 4 Shorts use {len(flat)} planned pictures, {len(set(flat))} distinct", flush=True)
    print("anchored on pauses:", [int(c['anchored']) for c in cues])
    shown = [i for _, _, i, _, _ in tl]
    assert len(shown) == len(set(shown)), "picture repeated inside this Short"
    if "--check" in sys.argv:
        for i in set(shown):
            pic_path(i)
        return
    if "--frames" in sys.argv:
        for k in sys.argv[sys.argv.index("--frames") + 1].split(","):
            t0, t1, idx, a, b = tl[int(k)]
            f = next(shot_frames(idx, a, b, 1))
            cv2.imwrite(os.path.join(WORK, f"frame_{k}.png"), f)
        return
    narr = os.path.join(PROJ, "voice", "narration.wav")
    write_wav(narr, audio)
    run_total = min(total, LIMIT) if LIMIT else total
    phr = phrases(cues)
    with open(os.path.join(PROJ, SLUG + ".ta.srt"), "w", encoding="utf8") as f:
        for i, p in enumerate(phr, 1):
            f.write(f"{i}\n{srt_time(p['t0'])} --> {srt_time(p['t1'] + 0.05)}\n{p['text']}\n\n")
    ent, warn = en_entries(cues)
    with open(os.path.join(PROJ, SLUG + ".en.srt"), "w", encoding="utf8") as f:
        for i, (a, b, s) in enumerate(ent, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{s}\n\n")
    if warn:
        print("EN sentence count differs from Tamil (timed by text share):", warn)
    write_ass(phr, [(t0, t1) for t0, t1, k, *_ in tl if is_ai(k)], run_total)
    # audio: narration + drone bed 17 LU under, loudnorm
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import ascension_render as R
    bed = "music/drone_G.wav"
    gain = R.lufs(narr) - 17.0 - R.lufs(bed)
    mix = os.path.join(WORK, "mix.wav")
    fc = (f"[1:a]volume={gain:.2f}dB,atrim=0:{total:.2f},afade=t=in:st=0:d=1,afade=t=out:st={max(0, total - 2.5):.2f}:d=2.5[bed];"
          f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", narr, "-stream_loop", "-1", "-i", bed, "-filter_complex", fc, "-map", "[a]", "-ar", "48000", mix],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    final = os.path.join(PROJ, SLUG + (".mp4" if not LIMIT else "_TEST.mp4")); tmp = final + ".tmp.mp4"
    nframes = round(run_total * FPS)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", mix,
           "-vf", "ass=subs.ass:fontsdir=fonts,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-c:a", "aac", "-b:a", "192k",
           "-t", f"{run_total:.3f}", "-movflags", "+faststart", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=WORK)
    rows = [(round(t0 * FPS), round(t1 * FPS), i, a, b) for t0, t1, i, a, b in tl]      # cumulative clock: no per-shot rounding drift
    rows[0] = (0, rows[0][1]) + rows[0][2:]
    rows[-1] = rows[-1][:1] + (round(total * FPS),) + rows[-1][2:]
    prev, done = None, 0
    for f0, f1, idx, a, b in rows:
        assert f0 == done, (f0, done)
        for i, fr in enumerate(shot_frames(idx, a, b, f1 - f0)):
            if f0 + i >= nframes:
                break
            if prev is not None and i < DIS:
                al = (i + 1) / (DIS + 1)
                fr = cv2.addWeighted(fr, al, prev, 1 - al, 0)
            tt = (f0 + i) / FPS
            if tt > run_total - 0.8:
                fr = (fr.astype(np.float32) * max(0.0, (run_total - tt) / 0.8)).astype(np.uint8)
            p.stdin.write(fr.tobytes())
            last = shot_last = fr
        prev, done = shot_last, f1
        if f1 >= nframes:
            break
    p.stdin.close(); p.wait()
    if p.returncode:
        raise SystemExit("ffmpeg failed")
    os.replace(tmp, final)
    print("FINAL", final, flush=True)


if __name__ == "__main__":
    main()
