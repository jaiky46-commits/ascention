# -*- coding: utf-8 -*-
r"""Deepam Shorts renderer: stills + Kumar timing.json -> 1080x1920 mp4 with steady zoom, burned Tamil captions, music bed, .ta/.en srt.
    .venv\Scripts\python tools\dsh_render.py <short-folder-name>   (reads DSH_DATA[<name>] below)"""
import json, os, re, subprocess, sys
FFB = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FFB + os.pathsep + os.environ["PATH"]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = r"D:\Claude Project\Ascension"
FPS = 30
EN_CTA = ["The full answer is in the linked video! Do watch it!", "To keep learning temple stories like this, subscribe to our channel now!"]
DATA = {
 "thiruvannamalai-deepam-short-1": {
  "pics": [  # image for spoken line 1..13 (file names in Flow\)
   "Boy_pointing_at_mountain_flame_371db0f5.jpg", "Boy_looking_at_lamp_flame_aa4dfb90.jpg", "Crowd_celebrating_festival_at_dusk_5bd6e8b3.jpg",
   "Priest_lighting_lamps_in_temple_6f7df2ca.png", "Temple_town_during_Karthigai_Deepam_931a7115.jpg", "Devotees_lighting_flame_on_mountain_15840329.jpg",
   "Crowd_celebrating_festival_at_night_e51c0be7.jpg", "Boy_watching_mountain_flame_897d3ff6.jpg", "Flame_rising_over_temple_town_91691aaa.jpg",
   "Flame_glowing_on_mountain_peak_5f890531.jpg", "Lamps_at_doorstep_with_question_b4d19303.jpg", "Mountain_flame_glowing_with_button_66566af8.jpg",
   "Lamp_glow_at_festival_8f8eb5f8.jpg"],
  "en": ["A flame burns on top of the Thiruvannamalai hill. What is it?", "Just a lamp? No - they say it is far greater!",
   "Why do lakhs of people gather to see it?", "Dawn. Lamps are lit inside the temple - a symbol of the five elements!",
   "Six in the evening. The sun sets. At the same moment, the full moon rises!",
   "On a peak 2,668 feet high, a flame rises in a huge cauldron full of ghee!",
   "Below, lakhs of voices cry out as one: \"Annamalaiyarukku Arohara!\"", "But... devotees do not see it as just a fire!",
   "To them it is Shiva's light, with no beginning or end, appearing again - so the belief goes!",
   "Visible from many kilometres away, that light burns for many days!",
   "What is this one night called in Kerala? What sweet is made at home that day?"] + EN_CTA},
 "thiruvannamalai-deepam-short-2": {
  "pics": ["Clay_lamp_with_smoke_flame_2c695c6e.jpg", "Mountain_and_town_at_night_a711331d.jpg", "Boy_holding_lamp_3b561edf.png",
   "Pillar_of_fire_rising_e6e2652b.jpg", "Devas_praying_before_golden_light_38ef8c90.png", "Mountain_fire_cooling_into_dawn_be2e80bc.png",
   "Mountain_glowing_during_festival*_f6167132.jpg", "Hand_lighting_clay_lamp_festival_7fea6a28.jpg", "Palm-leaf_manuscript_for_festival_403b5012.jpg",
   "Clay_lamps_glowing_during_festival_1056a0fd.jpg", "Swan_and_boar_searching_sky_dd77c68d.jpg", "Clay_lamp_glowing_for_festival_66650180.png",
   "Cartoon_lamp_lighting_festival_c*_3151f0da.jpg"],
  "en": ["What is Deepam? Just a clay lamp?", "But for this one lamp, a whole mountain has waited for centuries!",
   "Why does this one night matter so much?", "Once, the story says, Shiva rose as an endless pillar of fire.",
   "The devas begged: \"Lord, the world cannot bear your light. Take a calm form!\"",
   "Devotees believe that very light cooled and became the mountain.",
   "Shiva promised: \"Every Karthigai, I will appear again as light on the peak!\"",
   "Tradition says Deepam is the memory of that promise!",
   "But this is not only a story! Akananuru, about two thousand years old, speaks of Karthigai lamps!",
   "Even today, rows of clay lamps shine at every doorstep, joining the light of the mountain!",
   "Who told the truth among those who searched for the base and crown? Why is this the temple of fire among the five elements? Why walk around the hill?"] + EN_CTA},
}
name = sys.argv[1]; D = DATA[name]; A = os.path.join(BASE, name)
led = json.load(open(os.path.join(A, "voice_pallavi", "timing.json"), encoding="utf8"))
assert len(led) == len(D["pics"]) == len(D["en"]), (len(led), len(D["pics"]), len(D["en"]))
W = os.path.join(A, "work"); os.makedirs(W, exist_ok=True)
total = led[-1]["start"] + led[-1]["dur"] + 1.2
starts = [l["start"] for l in led] + [total]
if "--check" in sys.argv:
    print(total); sys.exit()
def ts(t, srt=True):
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}" if srt else f"{h}:{m:02d}:{s:05.2f}"
# captions: chunks of <=4 words, time split by character count
ta_srt, en_srt, ass = [], [], []
k = 1
for i, l in enumerate(led):
    words = l["text"].split(); ch = [" ".join(words[j:j + 4]) for j in range(0, len(words), 4)]
    if len(ch) > 1 and len(ch[-1].split()) == 1: last = ch.pop(); ch[-1] += " " + last
    tot = sum(len(c) for c in ch); t = l["start"]
    for c in ch:
        d = l["dur"] * len(c) / tot
        ass.append(f"Dialogue: 0,{ts(t, False)},{ts(t + d, False)},Cap,0,0,0,,{c}")
        ta_srt.append(f"{k}\n{ts(t)} --> {ts(t + d)}\n{c}\n"); k += 1; t += d
    en_srt.append(f"{i + 1}\n{ts(l['start'])} --> {ts(l['start'] + l['dur'])}\n{D['en'][i]}\n")
open(os.path.join(A, name + ".ta.srt"), "w", encoding="utf8").write("\n".join(ta_srt))
open(os.path.join(A, name + ".en.srt"), "w", encoding="utf8").write("\n".join(en_srt))
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,Noto Sans Tamil,72,&H00FFFFFF,&H00FFFFFF,&H00101010,&H00101010,-1,0,0,0,100,100,0,0,1,7,0,2,60,60,300,1

[Events]
Format: Layer,Start,End,Style,MarginL,MarginR,MarginV,Effect,Text
"""
open(os.path.join(W, "subs.ass"), "w", encoding="utf-8-sig").write(hdr + "\n".join(ass) + "\n")
# clips
clips = []
for i, p in enumerate(D["pics"]):
    dur = starts[i + 1] - starts[i]; n = int(round(dur * FPS)); out = os.path.join(W, f"clip{i:02d}.mp4")
    z = f"zoompan=z='min(1.0+0.09*on/{n},1.09)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps={FPS}"
    vf = f"crop=iw:ih*0.95:0:0,scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,{z},format=yuv420p"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", __import__("glob").glob(os.path.join(A, "Flow", p))[0], "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out], check=True)
    clips.append(out); print("clip", i + 1, flush=True)
open(os.path.join(W, "clips.txt"), "w").write("".join(f"file '{c.replace(chr(92), '/')}'\n" for c in clips))
vid = os.path.join(W, "video_only.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(W, "clips.txt"), "-c", "copy", vid], check=True)
# burn captions + mix audio (music bed -24 dB under voice)
mus = os.path.join(ROOT, "music", "spiritual_pad.mp3")
fd = os.path.join(BASE, "thiruvannamalai-part1-short-1", "work", "fonts")
ass_p = os.path.join(W, "subs.ass").replace("\\", "/").replace(":", "\:"); fd_p = fd.replace("\\", "/").replace(":", "\:")
final = os.path.join(A, name + ".mp4")
fc = f"[0:v]null[v];[1:a]volume=1.0[vo];[2:a]volume=0.063,atrim=0:{total},afade=t=out:st={total-2}:d=2[m];[vo][m]amix=inputs=2:duration=first:normalize=0[a]"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", os.path.join(A, "voice_pallavi", "narration.wav"), "-stream_loop", "-1", "-i", mus,
                "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final], check=True)
print("DONE", final, f"{total:.1f}s")
