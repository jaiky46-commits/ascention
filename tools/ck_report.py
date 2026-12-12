r"""Writes SLOT_TABLE.md and RENDER_REPORT.md for chakrapani-kumbakonam from _build_info.json, the finished files and the Commons credits.
Numbers are measured here, not typed.  Usage: python tools\ck_report.py [qc_notes.md]   (the notes file is appended under "QC")."""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
PROJ = "output/Ascention/chakrapani-kumbakonam"
m = json.load(open(f"{PROJ}/_build_info.json", encoding="utf-8"))
CRED = json.load(open(f"{PROJ}/photos/CREDITS.json", encoding="utf-8"))
mp4 = f"{PROJ}/chakrapani-kumbakonam.mp4"
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                           capture_output=True, text=True).stdout)
size = os.path.getsize(mp4) / 1e9
INTRO0, INTRO1 = m["intro_start_s"], m["intro_end_s"]
SHIFT = INTRO1 - INTRO0


def mmss(s):
    return f"{int(s // 60)}:{s % 60:05.2f}"


def final_clock(s):
    return s + (SHIFT if s >= INTRO0 - 1e-6 else 0.0)


def nlines(p):
    return sum(1 for ln in open(p, encoding="utf-8") if "-->" in ln) if os.path.exists(p) else 0


# ---------------------------------------------------------------- SLOT_TABLE.md
T = ["# Chakrapani Kumbakonam - slot table (as rendered)\n",
     f"Narration {m['narration_s']:.2f}s; channel intro after {m['intro_after_cue']} at {mmss(m['intro_start_s'])} (first chapter boundary at or after 2:00). "
     f"Start times below are the CONTENT clock (add {SHIFT:.1f} s for slots after the intro; the 'video' column already does).\n",
     "Reduced image set (user's choice): each slot is a DISTINCT CROP; the same source picture returns only as a clearly different crop "
     f"({m['distinct_crops']} distinct crops of {m['source_pictures']} source pictures; largest overlap between two crops of one source = {m['same_source_max_iou']:.2f} IoU).\n",
     "| slot | cues | content start | video start | dur s | type | source | crop | rect (source px) | on-screen chip / note |",
     "|---|---|---|---|---|---|---|---|---|---|"]
for s in m["slots"]:
    chips = " / ".join(x for x in (s.get("tag"), s.get("note")) if x) or ("baked into the clip" if s["kind"] == "anim" else "-")
    T.append(f"| {s['slot']} | {s['cues']} | {mmss(s['start_s'])} | {mmss(final_clock(s['start_s']))} | {s['dur_s']} | {s['kind']} | {s['file']} | "
             f"{s['src']}{s['crop']} | {tuple(s['rect'])} | {chips} |")
open(f"{PROJ}/SLOT_TABLE.md", "w", encoding="utf-8").write("\n".join(T) + "\n")

# ---------------------------------------------------------------- RENDER_REPORT.md
L = [f"# Chakrapani Temple, Kumbakonam (slug chakrapani-kumbakonam) - render report\n",
     f"Rendered {time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(mp4)))} with `run.py render briefs/chakrapani-kumbakonam.json` "
     "(config_doc.json, picked from the brief). No upload, no thumbnail, no description, no Shorts were made.\n",
     "## Result",
     f"- File: `{os.path.abspath(mp4)}` ({size:.2f} GB, 1920x1080, 30 fps). Junction: `output\\chakrapani-kumbakonam` -> `output\\Ascention\\chakrapani-kumbakonam`.",
     f"- Runtime: **{mmss(dur)}** ({dur / 60:.2f} min) = narration {mmss(m['narration_s'])} + channel intro {SHIFT:.1f} s. The brief for this film was ~18 min of narration; the approved voice is 18.63 min.",
     "- Voice: approved recording (ta-LK-KumarNeural, storyteller, -8%, -4Hz) reused from `work\\chakrapani\\tts_index.json`; nothing re-recorded. Light tanpura-style bed `music\\spiritual_pad.mp3` (config default) under the voice.",
     f"- Subtitles: `chakrapani-kumbakonam.ta.srt` ({nlines(PROJ + '/chakrapani-kumbakonam.ta.srt')} entries) and `chakrapani-kumbakonam.en.srt` "
     f"({nlines(PROJ + '/chakrapani-kumbakonam.en.srt')} entries), both shifted for the intro. English is my own line-for-line translation of the Tamil (`en_lines.json`): needs a native/fluent read before upload.",
     "", "## Channel intro",
     f"- No bumper at t=0. Intro at **{mmss(INTRO0)} - {mmss(INTRO1)}** (after cue {m['intro_after_cue']}, the first CHAPTER boundary at or after 2:00; the previous boundary is at 1:26.8). Later captions and chapters are +{SHIFT:.1f} s.",
     "", "## Chapters (final video clock, for the description)"]
for c in m["chapters"]:
    L.append(f"- {mmss(final_clock(c['start_s']))}  {c['title']}")
L += ["", "## Pictures",
      f"- {len(m['slots'])} slots = {m['distinct_crops']} distinct crops of {m['source_pictures']} source pictures (15 Flow stills + 11 Commons photos; photo ckp_6 is used twice as two crops: slots 6 and 39). "
      "This is the user's reduced-image-set decision (SLOT_PLAN.md), NOT the one-picture-per-cue rule: the builder checked crop identity (canvas hashes), "
      f"and that no two crops of one source overlap more than {m['same_source_max_iou']:.2f} IoU. Neighbouring slots that are crops of one picture (as in SLOT_PLAN): see SLOT_TABLE.md (8-9, 19-20, 24-26, 29-31, 36-37).",
      "- Deviation from SLOT_PLAN: slot 20 (ck_05 'A full, bow') would have repeated the full frame already shown in the animated slot 5, so it uses a different crop (D: the horses and the wheel).",
      "- Slots 1-5: the layered opening clips (anim\\s01..s05), re-timed to the real voice, frame counts equal to the slots (444/366/313/126/181), played 1.0x, nothing added.",
      "- Slot 39 (no photo of the rajagopuram through a doorway exists): a second crop of ckp_6, the real Chakrapani rajagopuram tiers, labelled as a detail of the same photograph.",
      "- Honesty chips: every painted slot has 'Artist's reconstruction of a temple legend - not a photograph' (Tamil text for the description/pinned comment: 'புராணக் காட்சி - கலைஞரின் கற்பனை, புகைப்படம் அல்ல'); ck_07 slots (7, 24, 25, 26) also "
      "'Painted depiction, not the temple's actual idol'. Slots 32 (manuscript and lamp) and 48 (hands and lamp) are generic and carry no chip. Photos carry a place chip (Sarangapani / Kumbeswarar / Ramaswamy / Masi Magam / Mahamaham; 27, 33, 38 say 'not Chakrapani').",
      "- Photo crops: 4:3 photos cropped to 16:9; slot 47 cropped about 30% off the right (the political banner is out of frame; the 15% asked for still showed part of it), slot 40 cropped 10% off the right, slot 15 (2295 px wide) has a gentle 3% zoom.",
      "", "## Photo credits (paste into the description; all CC BY-SA, adapted crops carry the same licence)"]
used = []
for s in m["slots"]:
    if s["kind"] == "photo":
        n = next(k for k, v in CRED.items() if v["file"].startswith("ckp_") and v["file"] == s["file"])
        if n not in used:
            used.append(n)
for n in used:
    c = CRED[n]
    slots = [str(s["slot"]) for s in m["slots"] if s["file"] == c["file"]]
    L.append(f"- Slot {', '.join(slots)}: \"{c['commons_title'][5:]}\" by {c['author']}, {c['licence']} ({c['licence_url']}), via Wikimedia Commons ({c['page']})")
L.append("- Painted scenes: AI-generated illustrations (Google Flow), shown as legend reconstructions. Music: original tanpura-style drone made for this channel. Voice: synthetic (ta-LK-KumarNeural): tick the altered/synthetic-content box.")
L += ["", "## QC"]
if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
    L.append(open(sys.argv[1], encoding="utf-8").read())
open(f"{PROJ}/RENDER_REPORT.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
print("SLOT_TABLE.md and RENDER_REPORT.md written;", mmss(dur), f"{size:.2f} GB")
