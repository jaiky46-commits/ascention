# -*- coding: utf-8 -*-
r"""Yali Part 1 HyperFrames inserts (standalone, explicit durations like palani_hf.py).
    .venv\Scripts\python tools\yali_hf.py write        # HTML projects only (cheap) -> <proj>\hf\_src\<name>
    .venv\Scripts\python tools\yali_hf.py render       # mp4s; WAITS until the voice queue logs 'ALL DONE' (CPU rule: never beside the voice)
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hf_inserts as H

OUT = "D:/Claude Project/Ascension/yali-part1/hf"
GATE = "D:/Claude Project/VoiceTest/yali_queue.log"

# name: (template, params, dur, S)   S = sentence start times on the insert's own clock
HF = {
    "hf_y_size": ("bars", {
        "title": "அளவு — ஒரு கற்பனைக் கணக்கு", "tag": "கற்பனைச் சிந்தனை",
        "rows": [("ஆண் சிங்கம்", 190, 0, 0, "≈ 190 கிலோ"),
                 ("ஆசிய ஆண் யானை", 4500, 1, 0, "≈ 4–5 டன்"),
                 ("யாளி (கற்பனை)", 5000, 2, 0, "5 டன்+ ?")],
        "unit": ""}, 15.0, [0.6, 4.4, 9.0]),
    "hf_y_types": ("chips", {
        "title": "யாளியின் வகைகள்", "tag": "சிற்ப மரபு",
        "groups": [(0, ["சிம்ம — சிங்கத் தலை", "கஜ — யானைத் தலை", "அஸ்வ — குதிரை முகம்", "நர — மனித முகம்", "ஸ்வான — நாய் முகம்"])],
        "step": 3.0, "final_s": 16.6, "sub": "ஒவ்வொரு தூணுக்கும் ஒரு புதிய முகம்"}, 20.0, [0.0, 18.0]),
    "hf_y_poems": ("columns", {
        "title": "சங்கப் பாடல்களில் ஆளி", "tag": "அகநானூறு",
        "cols": [("அகநானூறு 78 · 252", "ஆளியைக் கண்டு யானை துணையை அணைக்கும்; வரிப்புலி நடுங்கும்"),
                 ("அகநானூறு 381", "“ஆளி நன்மான்” — வலிமை மிக்க நல்ல விலங்கு")],
        "col_w": 760, "col_h": 420, "col_s": [1.5, 6.5], "foot": ("கவிஞர்கள் பார்த்தது எதை?", 1, 5.5), "foot_size": 54}, 14.0, [0.0, 7.0]),
    "hf_y_know": ("columns", {
        "title": "நமக்குத் தெரிந்ததும் தெரியாததும்", "tag": "நேர்மையான முடிவு",
        "cols": [("தெரிந்தது", "சங்கப் பாடல்களில் ஆளி · ஆயிரம் ஆண்டுச் சிற்பங்கள் · காவல் சின்னம்"),
                 ("தெரியாதது", "உண்மை விலங்கா? சிங்கமா? முதல் யாளி எங்கே? எந்தத் தெய்வத்தின் வாகனம்?")],
        "col_w": 780, "col_h": 440, "col_s": [1.2, 8.2], "foot": ("எலும்பு இல்லை · படிமம் இல்லை · சிற்பங்கள் உண்டு", 1, 5.5), "foot_size": 50}, 16.0, [0.0, 8.0]),
}


def write(names=None):
    for name, (tpl, p, dur, S) in HF.items():
        if names and name not in names:
            continue
        H.stage(f"{OUT}/_src/{name}", tpl, dict(p), dur, S=S)
        print(f"{name:12s} {tpl:8s} {dur:4.1f}s")


def gate():
    while "ALL DONE" not in open(GATE, encoding="utf-8", errors="replace").read():
        print(time.strftime("%H:%M:%S"), "waiting for ALL DONE in", GATE, flush=True)
        time.sleep(240)


def render(names=None):
    gate()
    for name in HF:
        if names and name not in names:
            continue
        out = f"{OUT}/{name}.mp4"
        if os.path.exists(out) and os.path.getsize(out) > 10000:
            print("skip (done):", out); continue
        ok, txt = H.lint_dir(f"{OUT}/_src/{name}")
        if not ok:
            print(txt[-1200:]); raise SystemExit("lint failed " + name)
        H.render_dir(f"{OUT}/_src/{name}", out, 2)
        print("rendered:", out, flush=True)


if __name__ == "__main__":
    cmd, names = sys.argv[1], sys.argv[2:]
    {"write": write, "render": render}[cmd](names or None)
