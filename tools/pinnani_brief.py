r"""Pinnani: narration timings + visual plan -> a run.py brief with pre-recorded cue audio.

    .\.venv\Scripts\python tools\pinnani_brief.py "D:\Claude Project\Pinnani\ep01-ambassador"
Needs <ep>\audio\narration.wav + timings.json (tools/pinnani_tts.py), <ep>\visual_plan.json
({chapter_id: [image codes]}) and <ep>\flow\<code>.jpg|png. Each chapter's paragraphs are split
across its images by time (one cue per image, cut at paragraph starts), so a picture holds for a
whole thought. Writes briefs/pinnani-<slug>.json and junctions output/pinnani-<slug> -> <ep>\render.
Then: .\mv.cmd --config config_pinnani.json render briefs\pinnani-<slug>.json
"""
import json
import os
import subprocess
import sys


def main():
    ep = sys.argv[1].rstrip("/\\")
    slug = "pinnani-" + os.path.basename(ep)
    t = json.load(open(os.path.join(ep, "audio", "timings.json"), encoding="utf-8"))
    plan = json.load(open(os.path.join(ep, "visual_plan.json"), encoding="utf-8"))
    sents = t["sentences"]
    hf_path = os.path.join(ep, "hf_inserts.json")
    hf = {k: v for k, v in json.load(open(hf_path, encoding="utf-8")).items() if not k.startswith("_")}         if os.path.exists(hf_path) else {}

    def img(code):
        for ext in (".jpg", ".png", ".jpeg"):
            p = os.path.join(ep, "flow", code + ext)
            if os.path.exists(p):
                return p
        raise FileNotFoundError(f"image {code} missing in {ep}\flow")

    # paragraph -> [sentences], in order
    paras, order = {}, []
    for s in sents:
        if s["para"] not in paras:
            paras[s["para"]] = []
            order.append(s["para"])
        paras[s["para"]].append(s)
    groups = []  # (image code, [paragraph ids])
    for ch in [c["id"] for c in t["chapters"]]:
        ch_paras = [p for p in order if paras[p][0]["chapter"] == ch]
        codes = plan[ch]
        start = paras[ch_paras[0]][0]["start"]
        end = paras[ch_paras[-1]][-1]["end"]
        k = min(len(codes), len(ch_paras))
        cut, acc = [[] for _ in range(k)], 0
        for p in ch_paras:  # place each paragraph by where its midpoint falls in the chapter
            mid = (paras[p][0]["start"] + paras[p][-1]["end"]) / 2
            i = min(k - 1, int((mid - start) / (end - start) * k))
            i = max(i, acc)  # stay in order
            cut[i].append(p)
            acc = i
        ch_groups = [(code, ps) for code, ps in zip(codes, cut) if ps]
        # a shot under 6 s just flashes past (hook's one-word "Ambassador." line): fold it into its neighbour
        span = lambda ps: paras[ps[-1]][-1]["end"] - paras[ps[0]][0]["start"]
        i = 0
        while i < len(ch_groups) and len(ch_groups) > 1:
            if span(ch_groups[i][1]) < 6.0:
                j = i - 1 if i > 0 else i + 1
                lo, hi = sorted((i, j))
                keep = ch_groups[j][0]
                ch_groups[lo:hi + 1] = [(keep, ch_groups[lo][1] + ch_groups[hi][1])]
                i = 0
                continue
            i += 1
        # a paragraph with a HyperFrames insert becomes its own shot (the animation covers exactly that paragraph)
        for code, ps in ch_groups:
            run = []
            for p in ps:
                ptext = " ".join(x["text"] for x in paras[p])
                name = next((v[0] for k, v in hf.items() if ptext.startswith(k)), None)
                if name:
                    if run:
                        groups.append((code, run, None))
                        run = []
                    groups.append((code, [p], name))
                else:
                    run.append(p)
            if run:
                groups.append((code, run, None))

    seg_dir = os.path.join(ep, "audio", "cues")
    os.makedirs(seg_dir, exist_ok=True)
    narration = os.path.join(ep, "audio", "narration.wav")
    cues, used = [], {}
    for n, (code, ps, hf_name) in enumerate(groups):
        c_start = 0.0 if n == 0 else paras[ps[0]][0]["start"]
        c_end = paras[groups[n + 1][1][0]][0]["start"] if n + 1 < len(groups) else t["duration"]
        wav = os.path.join(seg_dir, f"c{n + 1:03d}.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", narration, "-ss", f"{c_start:.3f}", "-to", f"{c_end:.3f}",
                        "-c:a", "pcm_s16le", wav], check=True)
        cue_sents = [{"text": s["text"], "offset_s": round(s["start"] - c_start, 3),
                      "duration_s": round(s["end"] - s["start"], 3)} for p in ps for s in paras[p]]
        k = used.get(code, 0)
        used[code] = k + 1
        # a reused image gets a different crop and the opposite zoom
        visual = {"kind": "bg", "src": img(code), "darken": 0.05, "bias_x": [0.5, 0.3, 0.7][k % 3], "bias_y": 0.5,
                  "motion": "zoom_in" if (n + k) % 2 == 0 else "zoom_out"}
        mp4 = os.path.join(ep, "render", "hf", f"{hf_name}.mp4") if hf_name else None
        if mp4 and os.path.exists(mp4):
            visual = {"kind": "clip", "src": mp4, "darken": 0.0, "photo": img(code)}
        elif hf_name:
            visual["photo"] = img(code)  # hf_inserts.py uses it as the blurred backdrop
        cues.append({"id": f"c{n + 1:03d}", "text": " ".join(s["text"] for s in cue_sents),
                     "audio_file": wav, "sentences": cue_sents, "visual": visual, **({"hf": hf_name} if hf_name else {})})
    brief = {"slug": slug, "ep_dir": ep, "title": os.path.basename(ep), "description": "", "source": "see sources.md",
             "tags": [], "cues": cues}
    os.makedirs("briefs", exist_ok=True)
    out = os.path.join("briefs", f"{slug}.json")
    json.dump(brief, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    link = os.path.join("output", slug)
    target = os.path.join(ep, "render")
    os.makedirs(target, exist_ok=True)
    if not os.path.exists(link):
        subprocess.run(["cmd", "/c", "mklink", "/J", os.path.abspath(link), target], check=True, capture_output=True)
    print(f"{out}: {len(cues)} cues over {t['duration'] / 60:.1f} min; images used {len(used)}; "
          f"HyperFrames {sum(1 for c in cues if c.get('hf'))} ({sum(1 for c in cues if c['visual']['kind'] == 'clip')} rendered)")


if __name__ == "__main__":
    main()
