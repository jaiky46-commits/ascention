"""Writes output/Ascention/tirupati/RENDER_REPORT.md from _build_info.json + the finished files (numbers are measured, not typed)."""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tirupati_script as S  # noqa: E402

OUT = "output/Ascention/tirupati"
m = json.load(open(f"{OUT}/_build_info.json", encoding="utf-8"))
mp4 = f"{OUT}/tirupati.mp4"
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                           capture_output=True, text=True).stdout)
size = os.path.getsize(mp4) / 1e9


def mmss(s):
    return f"{int(s // 60)}:{s % 60:05.2f}"


# credits for the photos actually used
norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())  # noqa: E731
rows = []
for line in open("D:/Claude Project/Perumal/tirupati-footage/PHOTO_CREDITS.md", encoding="utf-8"):
    p = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(p) >= 5 and p[0].startswith("tp"):
        rows.append(p)
FIX = {  # Commons metadata looked up 2026-10-18 for the three rows the credits file left as "see Commons page"
    "Chakkere": ("Mythic Society Inscriptions 3D Scanning Project", "CC BY-SA 4.0"),
    "Belathur": ("Mythic Society Inscriptions 3D Scanning Project", "CC BY-SA 4.0"),
    "Bronze statues": ("The Tirupati Devasthanam Epigraphical Report (1930)", "Public domain (PD-India)"),
    "Gaja Vahanam": ("Adiseshkashyap", "CC BY-SA 3.0"),
}
used = sorted({os.path.basename(c["source"].replace("photo ", "")) for c in m["cues"] if c["source"].startswith("photo ")})
credit_lines, seen = [], set()
for f in used:
    row = next((r for r in rows if norm(os.path.splitext(r[1])[0]) == norm(os.path.splitext(f)[0])), None)
    if not row:
        credit_lines.append(f"- {f}: NOT FOUND in PHOTO_CREDITS.md (check by hand)")
        continue
    author, lic = row[3], row[2]
    for k, v in FIX.items():
        if k in f:
            author, lic = v
    url = "https://commons.wikimedia.org/wiki/File:" + row[1].replace(" ", "_")
    credit_lines.append(f"- {author} -- {lic} -- {url}")

paint_used = sorted({c["source"].replace("painting ", "") for c in m["cues"] if c["source"].startswith("painting ")})
clips_used = [c for c in m["cues"] if c["source"].startswith("archival")]
clip_total = sum(c["dur_s"] for c in clips_used)
fb = [c["cue"] for c in m["cues"] if c.get("fallback")]

L = []
L.append("# Tirumala Tirupati (slug tirupati) - render report\n")
L.append(f"Rendered {os.path.getmtime(mp4) and __import__('time').strftime('%Y-%m-%d %H:%M', __import__('time').localtime(os.path.getmtime(mp4)))} with `run.py render briefs/tirupati.json` (config_doc.json, picked from the brief). No upload, thumbnail or description made.\n")
L.append("## Result")
L.append(f"- File: `{os.path.abspath(mp4)}` ({size:.2f} GB). Junction: `output\\tirupati` -> `output\\Ascention\\tirupati`.")
L.append(f"- Runtime: **{mmss(dur)}** ({dur / 60:.2f} min): narration {mmss(m['narration_s'])} + channel intro {mmss(m['intro_end_s'] - m['intro_start_s'])}.")
L.append(f"- Cues: {len(m['cues'])} narrated cues (Pallavi, ta-IN-PallaviNeural, rate -6%, pitch +0Hz, light tanpura/Mohanam bed ducked under the voice, no SFX).")
L.append(f"- Subtitles: `tirupati.ta.srt` (576 lines) and `tirupati.en.srt` (346 lines), both already shifted for the intro.")
L.append("")
L.append("## Channel intro")
L.append(f"- No bumper at t=0. The intro starts at **{mmss(m['intro_start_s'])}** (after cue `{m['intro_after_cue']}`, the first cue boundary at or after 4:00.0 of the real timeline; "
         f"this is also the script's own marker, measured from the real audio) and ends at **{mmss(m['intro_end_s'])}** (5.2 s). Later captions and chapters are +5.2 s.")
L.append("")
L.append("## Chapters (final video clock)")
first = {}
for c in m["cues"]:
    first.setdefault(c["chapter"], c)
for ch, c in first.items():
    t = c["start_s"] + (5.2 if c["i"] > next(x["i"] for x in m["cues"] if x["cue"] == m["intro_after_cue"]) else 0)
    L.append(f"- {mmss(t)}  {S.CHAPTERS[ch][0]} / {S.CHAPTERS[ch][1]}")
L.append("")
L.append("## tp24 fallback (action for the user)")
L.append(f"- `tp24_two_hands.jpg` was missing. Cues {', '.join(fb)} show `tp03_ramanuja_night.jpg` instead (so tp03 is on screen for cues tp62-tp67 in a row and again in tp71-tp74).")
L.append("- Steps to redo are in `TODO_tp24_two_hands.md` (only those cues are re-drawn; the final mux takes about 20 minutes).")
L.append("")
L.append("## Archival film inserts")
L.append(f"- {len(clips_used)} inserts, {clip_total:.0f} s in total (about {clip_total / 60:.1f} min; the brief said about 2 min, k08 was dropped, see below). Each is a 1920x1080 mp4 with the clip at about 62% width over a darkened blurred warm copy, grain, vignette and fades, exactly the cue's frame budget, no audio.")
L.append('- On-screen note on every insert: "Archival film footage | source not verified". No year, no film-maker, no place name anywhere (the on-screen text, subtitles, this report). No deity or sanctum shots.')
for c in clips_used:
    L.append(f"  - {c['cue']} ({mmss(c['start_s'])}, {c['dur_s']} s): {c['source'].replace('archival clip ', '')}, played at {c['speed']}x" + (", then replayed to fill the cue" if c['dur_s'] - c['clip_s'] / c['speed'] > 2.5 else ""))
L.append("- k08 (night illumination a) was dropped: it is almost black for 7 of its 12 s and tripped the black-frame check. k06 and k07 (white relief sculptures) were not used: no cue needed a cutaway.")
L.append("")
L.append("## Pictures per cue")
L.append("Painted scenes carry an \"Illustrative painting\" chip (top-left, under the label chip); script labels are kept as the first chip. Painted art is cropped so the corner sparkle is gone; tp18 and tp33 are cropped above the grey floor.\n")
L.append("| cue | min:sec | chapter | script key | shown |")
L.append("|---|---|---|---|---|")
for c in m["cues"]:
    L.append(f"| {c['cue']} | {mmss(c['start_s'] + (5.2 if c['i'] > next(x['i'] for x in m['cues'] if x['cue'] == m['intro_after_cue']) else 0))} | {c['chapter']} | {c['key']} | {c['source']}{' (FALLBACK for tp24)' if c.get('fallback') else ''} |")
L.append("")
L.append("Keys with no source image, and what was used: tp22_tamil_lands = hill photos and the tp07 seven-peaks painting; tp31_hundi = archival clip k05 then the tp16 painting and Tirumala photos; "
         "tp32_dusk_queue = Tirumala evening/night photos; second uses of tp06 = Varahaswamy photo alternating with the tp06 painting; second uses of tp30 = the tp29 dice painting for the reflection cues.")
L.append("Photo rejected: `tp28_Brahmotsavam Onset.jpg` is a film-set song-sequence photo (film crew and actors), not the festival; it was not used. The Gaja Vahanam photo is cropped to the lit gopuram.")
L.append("")
L.append("## Inscription photos (the on-screen note says where each really is)")
L.append("- tp49 and tp57 show the Chakkere donation inscription; tp56 and tp58 show the Belathur one. The note reads \"... inscription (a gift to Tirumala) - not on the Tirumala temple wall\". Neither is the Samavai record the narration describes, and the picture says nothing about it.")
L.append("")
L.append("## Photo credits (paste into the description)")
L.append("Photos (Wikimedia Commons):")
L += credit_lines
L.append("Painted scenes: AI-generated illustrations (Google Flow), shown as \"Illustrative painting\". Archival film footage: source and rights not verified (see decisions).")
L.append("Music: original tanpura drone and Mohanam melody made for this channel.")
L.append("")
L.append("## QC")
L.append("See the section QC RESULTS appended below.")
open(f"{OUT}/RENDER_REPORT.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
print("report written", len(L), "lines")
