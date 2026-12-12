r"""Covers/thumbnails with REAL Tamil shaping. Pillow here has no libraqm, so pipeline.thumbnail draws Tamil vowel signs in the wrong place
(dotted circles, missing marks). This tool does the image work in Pillow and the Tamil text with ffmpeg's libass (the same shaper that
burns the captions): hook = orange fill + thick white outline, place badge = orange box. Formula: tools/../UPLOAD_STANDARD.md (cover formula).

    from tk_cover import make_cover
    make_cover(base_jpg, (1280,720)|(1080,1920), "hook?!", "திருக்கடையூர்", out_jpg, bias_x=0.5, bias_y=0.5)
"""
import glob
import os
import shutil
import subprocess
import tempfile

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.pathsep.join(glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))) + os.pathsep + os.environ["PATH"]


def _cover_fit(img, w, h, bx, by):
    iw, ih = img.size
    s = max(w / iw, h / ih)
    img = img.resize((round(iw * s) + 1, round(ih * s) + 1), Image.LANCZOS)
    x = round((img.width - w) * bx)
    y = round((img.height - h) * by)
    return img.crop((x, y, x + w, y + h))


def make_cover(base, size, hook, badge, out, bias_x=0.5, bias_y=0.5, hook_lines=None, fs_scale=1.0, lift=0, grad=1.0, margin_r=30):
    w, h = size
    vertical = h > w
    img = _cover_fit(Image.open(base).convert("RGB"), w, h, bias_x, bias_y)
    a = np.asarray(img).astype(np.float32)
    # warm lift + dark gradient rising from the bottom (hook sits on it)
    a = a * np.array([1.06, 1.0, 0.92], np.float32)
    g = np.clip((np.linspace(0, 1, h) - (0.50 if vertical else 0.52)) / (0.50 if vertical else 0.48), 0, 1) ** 1.4
    a = a * (1 - 0.82 * grad * g)[:, None, None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out + ".bg.png")
    fs = round(h * (0.074 if vertical else 0.135) * fs_scale)
    bfs = round(h * (0.030 if vertical else 0.052))
    text = hook if not hook_lines else (chr(92) + "N").join(hook_lines)     # chr(92) = backslash: ASS hard line break
    ass = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {w}\nPlayResY: {h}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
           f"Style: Hook,Noto Sans Tamil,{fs},&H001E8CFF,&H001E8CFF,&H00FFFFFF,&H00000000,1,0,0,0,100,100,0,0,1,{max(6, round(fs * 0.12))},0,2,30,{margin_r},{round(h * (0.085 if vertical else 0.07)) + lift},1\n"
           f"Style: Badge,Noto Sans Tamil,{bfs},&H00FFFFFF,&H00FFFFFF,&H00157FF0,&H00157FF0,1,0,0,0,100,100,0,0,3,{round(bfs * 0.45)},0,7,{round(w * 0.04)},0,{round(h * 0.035)},1\n\n"
           "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
           f"Dialogue: 0,0:00:00.00,0:00:05.00,Hook,,0,0,0,,{text}\n"
           f"Dialogue: 1,0:00:00.00,0:00:05.00,Badge,,0,0,0,,{badge}\n")
    tmp = os.path.join(ROOT, "work", "_cov")
    os.makedirs(tmp, exist_ok=True)
    af = os.path.join(tmp, "c.ass")
    open(af, "w", encoding="utf-8").write(ass)
    shutil.move(out + ".bg.png", os.path.join(tmp, "bg.png"))
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "work/_cov/bg.png", "-vf", "ass=work/_cov/c.ass:fontsdir=fonts", "-frames:v", "1", "-q:v", "2", "work/_cov/o.jpg"],
                       capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        raise RuntimeError(r.stderr[-800:])
    shutil.move(os.path.join(tmp, "o.jpg"), out)
    return out
