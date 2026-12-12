"""Visual segment rendering: a cover-fit Ken Burns pan/zoom on a source
image (subject portrait or atmosphere background), or a Pillow-composited
quote/chapter card, both driven through the same ffmpeg zoompan stage so
every shot in the film moves the same slow way. A fourth kind, `clip`,
carries its own motion (an AI-generated video file) instead of Ken Burns.

Visual kinds:
  portrait / bg  -- Ken Burns on an image file (spec["src"])
  quote          -- centered Tamil quote text on a dark or dimmed-photo card
  chapter        -- title-card style: big title + small channel name
  clip           -- a pre-rendered video file (spec["src"]), conformed to
                    the cue's exact frame budget -- see render_clip
"""
import os
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

CANVAS_SCALE = 1.2  # headroom for the zoom; canvas is rendered this much larger than the frame


def _font(config, weight="bold", size=64):
    path = config["text"]["font_bold"] if weight == "bold" else config["text"]["font_regular"]
    return ImageFont.truetype(path, size)


def _wrap(draw, text, font, max_width):
    words = text.split()
    lines, line = [], ""
    for w in words:
        candidate = (line + " " + w).strip()
        bbox = draw.textbbox((0, 0), candidate, font=font)
        if bbox[2] - bbox[0] <= max_width or not line:
            line = candidate
        else:
            lines.append(line)
            line = w
    if line:
        lines.append(line)
    return lines


def _cover_crop(img: Image.Image, target_w: int, target_h: int, bias_y: float = 0.35,
                 bias_x: float = 0.5) -> Image.Image:
    """bias_y positions the crop within vertical excess (landscape-ish targets,
    where the source is cropped top/bottom); bias_x positions it within horizontal
    excess (portrait/vertical targets like Shorts, cropped from a wider source,
    where the excess is in width, not height -- a fixed center crop there can
    miss an off-center face entirely, hence a tunable bias_x instead of the old
    always-centered `/2`)."""
    src_w, src_h = img.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h
    if src_ratio > target_ratio:
        new_h = target_h
        new_w = int(round(src_ratio * new_h))
    else:
        new_w = target_w
        new_h = int(round(new_w / src_ratio))
    img = img.resize((new_w, new_h), Image.LANCZOS)
    excess_w = new_w - target_w
    excess_h = new_h - target_h
    left = max(0, min(int(excess_w * bias_x), excess_w))
    top = max(0, min(int(excess_h * bias_y), excess_h))
    return img.crop((left, top, left + target_w, top + target_h))


def make_image_canvas(src_path: str, out_png: str, config: dict, bias_y: float = 0.35, darken: float = 0.15,
                       bias_x: float = 0.5, fill: bool = False):
    w, h = config["video"]["width"], config["video"]["height"]
    cw, ch = int(round(w * CANVAS_SCALE)), int(round(h * CANVAS_SCALE))
    img = Image.open(src_path).convert("RGB")
    upscale = max(cw / img.width, ch / img.height)
    if upscale > 1.15 and not fill:  # fill=True: always cover the frame (landscape art cropped for a Short)
        # a phone photo cover-cropped to 16:9 would be blown up and soft; show it
        # whole and sharp instead, over a blurred, darkened copy of itself
        back = _cover_crop(img, cw, ch, bias_y=bias_y, bias_x=bias_x)
        back = back.filter(ImageFilter.GaussianBlur(radius=cw / 60))
        back = Image.blend(back, Image.new("RGB", back.size, (0, 0, 0)), 0.45)
        fit = min(cw / img.width, ch / img.height)
        fg = img.resize((round(img.width * fit), round(img.height * fit)), Image.LANCZOS)
        back.paste(fg, ((cw - fg.width) // 2, (ch - fg.height) // 2))
        img = back
    else:
        img = _cover_crop(img, cw, ch, bias_y=bias_y, bias_x=bias_x)
    if darken > 0:
        black = Image.new("RGB", img.size, (0, 0, 0))
        img = Image.blend(img, black, darken)
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    img.save(out_png)


def make_quote_canvas(text: str, out_png: str, config: dict, bg_image: str | None = None,
                       label: str | None = None, style: str = "quote", scale: float = 1.0):
    w, h = config["video"]["width"], config["video"]["height"]
    cw, ch = int(round(w * CANVAS_SCALE)), int(round(h * CANVAS_SCALE))
    theme = config["theme"]

    if bg_image:
        img = Image.open(bg_image).convert("RGB")
        img = _cover_crop(img, cw, ch, bias_y=0.35)
        black = Image.new("RGB", img.size, (0, 0, 0))
        img = Image.blend(img, black, 0.55)
        img = img.filter(ImageFilter.GaussianBlur(radius=cw / 300))
    else:
        img = Image.new("RGB", (cw, ch), _hex(theme["bg_dark"]))

    draw = ImageDraw.Draw(img, "RGBA")
    accent = _hex(theme["accent"])
    ink = _hex(theme["ink"])

    if style == "chapter":
        title_size = int(cw * 0.05)
        sub_size = int(cw * 0.018)
        font_title = _font(config, "bold", title_size)
        font_sub = _font(config, "regular", sub_size)
    else:
        title_size = int(cw * (config["text"]["quote_size"] / config["video"]["width"]) * scale)
        font_title = _font(config, "bold", title_size)
        font_sub = _font(config, "regular", int(cw * 0.016))

    if not any("஀" <= ch <= "௿" for ch in text):
        # no Tamil in it (a "4 → 64" counter): the Tamil face lacks Latin/arrow glyphs
        font_title = _latin(config, title_size)
    max_w = int(cw * 0.72)
    lines = _wrap(draw, text, font_title, max_w)
    line_h = int(title_size * 1.35)
    block_h = line_h * len(lines)
    y = (ch - block_h) / 2 - (int(cw * 0.03) if label else 0)

    # accent rule above the text
    rule_w = int(cw * 0.06)
    draw.rectangle([(cw - rule_w) / 2, y - int(cw * 0.03), (cw + rule_w) / 2, y - int(cw * 0.028)], fill=accent)

    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font_title)
        lw = bbox[2] - bbox[0]
        draw.text(((cw - lw) / 2, y), line, font=font_title, fill=ink)
        y += line_h

    if label:
        if not any("஀" <= ch <= "௿" for ch in label):  # English label: the Tamil face has no Latin glyphs
            font_sub = _latin(config, font_sub.size)
        bbox = draw.textbbox((0, 0), label, font=font_sub)
        lw = bbox[2] - bbox[0]
        draw.text(((cw - lw) / 2, y + int(cw * 0.012)), label, font=font_sub, fill=accent)

    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    img.save(out_png)


def _hex(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def render_kenburns(canvas_png: str, out_mp4: str, duration_s: float, config: dict, motion: str = "zoom_in",
                     frames: int | None = None, overlay_png: str | None = None, parallax_src: str | None = None,
                     frames_dir: str | None = None):
    if config["render"].get("engine") == "cv2":
        return _render_smooth(canvas_png, out_mp4, config, motion, frames or max(1, round(duration_s * config["video"]["fps"])),
                              overlay_png, parallax_src, frames_dir)
    return _render_zoompan(canvas_png, out_mp4, duration_s, config, motion, frames, overlay_png)


_LAST_FRAME = {}  # last frame of the previous shot, for the dissolve into the next


def load_last_frame(mp4):
    """When a cached segment is reused, its last frame still feeds the next shot's dissolve."""
    import cv2
    cap = cv2.VideoCapture(mp4)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, n - 1))
    ok, fr = cap.read()
    if not ok:  # some encoders report one frame too many
        cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, n - 2))
        ok, fr = cap.read()
    cap.release()
    if ok:
        _LAST_FRAME["img"] = fr


def _grade_fn(w, h, look):
    """A gentle 'temple light' grade applied to every frame: warm lift in the
    highlights, cooler-neutral shadows, a touch of contrast and a soft vignette.
    Precomputed as per-channel lookup tables + one vignette mask, so it costs
    a couple of milliseconds a frame."""
    import cv2
    import numpy as np
    x = np.arange(256, dtype=np.float32) / 255.0
    c = look.get("contrast", 0.08)
    base = x + c * (x - 0.5) * (1 - np.abs(2 * x - 1))  # soft S-curve
    warm = look.get("warmth", 0.04)
    luts = [np.clip((base - warm * 0.6 * x) * 255, 0, 255),       # B
            np.clip((base + warm * 0.15 * x) * 255, 0, 255),      # G
            np.clip((base + warm * x) * 255, 0, 255)]             # R
    lut = np.stack(luts, axis=1).astype(np.uint8).reshape(256, 1, 3)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
    vig = (1 - look.get("vignette", 0.22) * np.clip((r - 0.35) / 0.65, 0, 1) ** 1.6)[:, :, None]

    def grade(fr):
        return (cv2.LUT(fr, lut).astype(np.float32) * vig).astype(np.uint8)
    return grade


def _parallax_setup(config, src, motion, cw, ch):
    """Light 2.5D drift (tools/depth.py, Depth Anything V2 Small on the CPU): the depth
    map only steers a few pixels of sideways camera drift, so near things slide a hair
    more than far things. Every pixel is still the real photo. Returns None -- plain
    zoom -- for text cards, 'still' shots, parallax off, or when the model is missing."""
    cfg = config["render"].get("parallax") or {}
    if not cfg.get("enabled") or not src or motion == "still":
        return None
    import sys
    import cv2
    import numpy as np
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
    try:
        import depth as _depth
        d = _depth.depth_map(src, size=(cw, ch))
    except Exception as e:  # noqa: BLE001 -- never let depth stop a render
        print(f"[parallax] skipped ({e})")
        return None
    if d is None:
        return None
    d = cv2.GaussianBlur(d, (0, 0), max(2.0, cw / 400))  # soft edges: no tearing at depth steps
    px = cfg.get("px", 14) * cw / (config["video"]["width"] * CANVAS_SCALE)  # drift in canvas pixels
    return {"depth": (d - 0.5).astype(np.float32), "px": float(px), "dir": cfg.get("direction", 1)}


def _parallax_frame(can, par, m, w, h, t):
    """One frame: the usual zoom affine, plus a depth-weighted sideways shift that eases
    from -px to +px across the shot."""
    import cv2
    import numpy as np
    ch, cw = can.shape[:2]
    inv = cv2.invertAffineTransform(m)
    xs, ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    sx = inv[0, 0] * xs + inv[0, 1] * ys + inv[0, 2]
    sy = inv[1, 0] * xs + inv[1, 1] * ys + inv[1, 2]
    d = cv2.remap(par["depth"], sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    shift = (2 * t - 1) * par["dir"] * par["px"]
    return cv2.remap(can, sx + shift * d * 2, sy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def _render_smooth(canvas_png, out_mp4, config, motion, frames, overlay_png, parallax_src=None, frames_dir=None):
    """Ken Burns drawn frame by frame with OpenCV: every frame is an affine
    resample of the canvas at a *fractional* scale (bicubic), so the zoom glides
    instead of stepping a whole pixel at a time the way ffmpeg zoompan does --
    the 'shaking' the user saw twice. The zoom is also slow and time-based
    (about 2% a second, 10% at most) rather than always 1.0 -> 1.2 per shot,
    which made short shots lurch."""
    import cv2
    import numpy as np
    w, h = config["video"]["width"], config["video"]["height"]
    fps = config["video"]["fps"]
    look = config["render"].get("look") or {}
    grade = _grade_fn(w, h, look) if look else None
    fade_n = int(round(look.get("dissolve_s", 0) * fps)) if look else 0
    prev = _LAST_FRAME.get("img") if fade_n else None
    if prev is not None and prev.shape[:2] != (h, w):
        prev = None
    can = cv2.imread(canvas_png, cv2.IMREAD_COLOR)
    ch, cw = can.shape[:2]
    base = cw / CANVAS_SCALE  # canvas width that fills the frame at zoom 1.0
    span = min(config["render"].get("zoom_max", 0.10), config["render"].get("zoom_rate", 0.02) * frames / fps)
    ov = None
    if overlay_png:
        o = cv2.imread(overlay_png, cv2.IMREAD_UNCHANGED).astype(np.float32)
        ov = (o[:, :, :3], o[:, :, 3:4] / 255.0)
    par = None if frames_dir else _parallax_setup(config, parallax_src, motion, cw, ch)
    plate = None
    if frames_dir:
        # 3D move (tools/photo3d.py): Blender frames are transparent where the mesh was cut at a
        # depth jump; a soft, still copy of the same photo shows through there
        k0 = w / (cw / CANVAS_SCALE)
        m0 = np.float32([[k0, 0, w / 2 - k0 * cw / 2], [0, k0, h / 2 - k0 * ch / 2]])
        plate = cv2.GaussianBlur(cv2.warpAffine(can, m0, (w, h), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT),
                                 (0, 0), 14).astype(np.float32)
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                          "-r", str(fps), "-i", "-", "-frames:v", str(frames),
                          "-c:v", "libx264", "-preset", config["render"]["preset"], "-crf", str(config["render"]["crf"]),
                          "-pix_fmt", "yuv420p", out_mp4], stdin=subprocess.PIPE)
    for i in range(frames):
        t = i / max(1, frames - 1)
        t = t * t * (3 - 2 * t)  # ease in/out: no jolt at the cut
        if motion == "still":
            z = 1.0
        elif motion == "zoom_out":
            z = 1.0 + span * (1 - t)
        else:
            z = 1.0 + span * t
        k = w / (base / z)
        m = np.float32([[k, 0, w / 2 - k * cw / 2], [0, k, h / 2 - k * ch / 2]])
        if frames_dir:
            f3 = cv2.imread(os.path.join(frames_dir, f"{i + 1:05d}.png"), cv2.IMREAD_UNCHANGED).astype(np.float32)
            a3 = f3[:, :, 3:4] / 255.0
            fr = (f3[:, :, :3] * a3 + plate * (1 - a3)).astype(np.uint8)
        elif par is not None:
            fr = _parallax_frame(can, par, m, w, h, t)
        else:
            fr = cv2.warpAffine(can, m, (w, h), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA,
                                borderMode=cv2.BORDER_REFLECT)
        if grade is not None:
            fr = grade(fr)
        if ov is not None:
            fr = (fr.astype(np.float32) * (1 - ov[1]) + ov[0] * ov[1]).astype(np.uint8)
        if prev is not None and i < fade_n:
            # dissolve out of the previous shot's last frame, inside this shot's own
            # frame budget -- a soft transition that leaves the audio clock untouched
            a = (i + 1) / (fade_n + 1)
            a = a * a * (3 - 2 * a)
            fr = cv2.addWeighted(fr, a, prev, 1 - a, 0)
        p.stdin.write(fr.tobytes())
    _LAST_FRAME["img"] = fr
    p.stdin.close()
    if p.wait():
        raise RuntimeError(f"ffmpeg failed for {out_mp4}")


def _render_zoompan(canvas_png, out_mp4, duration_s, config, motion="zoom_in", frames=None, overlay_png=None):
    w, h = config["video"]["width"], config["video"]["height"]
    fps = config["video"]["fps"]
    if frames is None:
        frames = max(1, int(round(duration_s * fps)))
    frames = max(1, frames)
    maxz = CANVAS_SCALE
    inc = (maxz - 1) / frames

    if motion == "zoom_out":
        z_expr = f"if(eq(on,1),{maxz},max(zoom-{inc:.8f},1.0))"
    else:
        z_expr = f"min(zoom+{inc:.8f},{maxz})"
    x_expr = "iw/2-(iw/zoom/2)"
    y_expr = "ih/2-(ih/zoom/2)"

    vf = f"zoompan=z='{z_expr}':d={frames}:x='{x_expr}':y='{y_expr}':s={w}x{h}:fps={fps},format=yuv420p"
    src = canvas_png
    if motion == "still":
        vf = f"scale={w}:{h}:flags=lanczos,fps={fps},format=yuv420p"
    else:
        # zoompan crops on whole input pixels, so a slow zoom on a ~1.2x canvas
        # moves in visible 1px jumps (the "shaking" the user reported).
        # Supersampling the canvas first makes each jump 1/N of an output pixel.
        n = config["render"].get("smooth_zoom", 1)
        if n > 1:
            src = canvas_png[:-4] + f".x{n}.png"
            with Image.open(canvas_png) as im:
                im.convert("RGB").resize((im.width * n, im.height * n), Image.LANCZOS).save(src)
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    # a fixed full-frame RGBA layer (story timeline bar, "Legend" chip) goes on
    # AFTER the zoom so it stays still while the picture moves under it
    inputs = ["-loop", "1", "-i", src]
    graph = ["-vf", vf]
    if overlay_png:
        inputs += ["-i", overlay_png]
        graph = ["-filter_complex", f"[0:v]{vf}[b];[b][1:v]overlay=0:0,format=yuv420p"]
    cmd = [
        "ffmpeg", "-y", *inputs,
        *graph, "-frames:v", str(frames),
        "-c:v", "libx264", "-preset", config["render"]["preset"], "-crf", str(config["render"]["crf"]),
        "-pix_fmt", "yuv420p", out_mp4,
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def render_clip(src_mp4: str, out_mp4: str, config: dict, frames: int, darken: float = 0.0):
    """Conforms a pre-rendered (e.g. MiniMax H3-generated) video clip to the
    cue's exact frame budget: cover-fit scale/crop to the output frame size,
    fps-convert from whatever the source was rendered at, then either trim
    or freeze-pad (tpad clone) so it lands on exactly `frames` -- same
    cumulative-clock discipline as render_kenburns, so a clip cue can't drift
    the film's audio/video sync the way per-cue rounding would."""
    w, h = config["video"]["width"], config["video"]["height"]
    fps = config["video"]["fps"]
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
          f"fps={fps},tpad=stop_mode=clone:stop_duration=999,setpts=PTS-STARTPTS")
    if darken > 0:
        vf += f",colorchannelmixer=rr={1 - darken}:gg={1 - darken}:bb={1 - darken}"
    vf += ",format=yuv420p"
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-i", src_mp4,
        "-vf", vf, "-frames:v", str(frames), "-an",
        # tpad's clone-padding silently mis-tags the output as 25fps (its
        # internal duration accounting overrides the `fps=` filter's rate
        # metadata) even though the right number of frames comes out --
        # verified experimentally: 150 frames without -r read back as
        # 6.0s/25fps, not 5.0s/30fps. -r forces the container's declared
        # rate to match what fps= actually produced, which is what every
        # cumulative-clock frame count in render.py assumes.
        "-r", str(fps),
        "-c:v", "libx264", "-preset", config["render"]["preset"], "-crf", str(config["render"]["crf"]),
        "-pix_fmt", "yuv420p", out_mp4,
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def render_anim(src_mp4: str, out_mp4: str, config: dict, frames: int, overlay_png: str | None = None,
                bias_x: float = 0.5, bias_y: float = 0.5):
    """An animated shot (a Google Flow "Frames to Video" clip) that then holds: the clip plays from the
    start of the shot, and if the narration runs longer than the clip, the picture continues on the clip's
    last frame with the same slow ease-in zoom the photo shots use, so the shot never freezes dead.
    Same grade, overlay (timeline bar / honesty chip) and dissolve-in as _render_smooth, and the clip is
    read frame by frame (never held in memory) and resampled to the output fps on the output clock."""
    import cv2
    import numpy as np
    w, h = config["video"]["width"], config["video"]["height"]
    fps = config["video"]["fps"]
    look = config["render"].get("look") or {}
    grade = _grade_fn(w, h, look) if look else None
    fade_n = int(round(look.get("dissolve_s", 0) * fps)) if look else 0
    prev = _LAST_FRAME.get("img") if fade_n else None
    if prev is not None and prev.shape[:2] != (h, w):
        prev = None
    ov = None
    if overlay_png:
        o = cv2.imread(overlay_png, cv2.IMREAD_UNCHANGED).astype(np.float32)
        ov = (o[:, :, :3], o[:, :, 3:4] / 255.0)
    cap = cv2.VideoCapture(src_mp4)
    sfps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    n_src = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if n_src <= 0:
        raise RuntimeError(f"cannot read clip {src_mp4}")

    def fit(fr):  # cover-fit to the output frame, biased crop (vertical Shorts crop the sides)
        fh, fw = fr.shape[:2]
        s = max(w / fw, h / fh)
        nw, nh = int(round(fw * s)), int(round(fh * s))
        fr = cv2.resize(fr, (nw, nh), interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
        x = int((nw - w) * bias_x)
        y = int((nh - h) * bias_y)
        return fr[y:y + h, x:x + w]

    n_clip = min(frames, int(n_src / sfps * fps))
    hold_n = frames - n_clip
    span = min(config["render"].get("zoom_max", 0.10), config["render"].get("zoom_rate", 0.02) * hold_n / fps)
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                          "-r", str(fps), "-i", "-", "-frames:v", str(frames),
                          "-c:v", "libx264", "-preset", config["render"]["preset"], "-crf", str(config["render"]["crf"]),
                          "-pix_fmt", "yuv420p", out_mp4], stdin=subprocess.PIPE)
    read_idx, cur, last = -1, None, None
    for i in range(frames):
        if i < n_clip:
            want = min(n_src - 1, int(i * sfps / fps))
            while read_idx < want:
                ok, fr = cap.read()
                if not ok:
                    break
                read_idx += 1
                cur = fr
            last = fit(cur)
            fr = last
        else:
            if last is None:  # (a clip with no readable frames would have raised above)
                raise RuntimeError(f"no frames read from {src_mp4}")
            t = (i - n_clip) / max(1, hold_n - 1)
            t = t * t * (3 - 2 * t)
            k = 1.0 + span * t
            m = np.float32([[k, 0, w / 2 - k * w / 2], [0, k, h / 2 - k * h / 2]])
            fr = cv2.warpAffine(last, m, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        if grade is not None:
            fr = grade(fr)
        if ov is not None:
            fr = (fr.astype(np.float32) * (1 - ov[1]) + ov[0] * ov[1]).astype(np.uint8)
        if prev is not None and i < fade_n:
            a = (i + 1) / (fade_n + 1)
            a = a * a * (3 - 2 * a)
            fr = cv2.addWeighted(fr, a, prev, 1 - a, 0)
        p.stdin.write(fr.tobytes())
    cap.release()
    _LAST_FRAME["img"] = fr
    p.stdin.close()
    if p.wait():
        raise RuntimeError(f"ffmpeg failed for {out_mp4}")


def render_segment(visual: dict, text_for_card: str, duration_s: float, cache_dir: str, config: dict,
                    frames: int | None = None) -> str:
    """Dispatches by visual['kind'] and returns the path to a silent video segment."""
    kind = visual["kind"]
    seg_id = visual["id"]
    canvas_png = os.path.join(cache_dir, f"{seg_id}.canvas.png")
    out_mp4 = os.path.join(cache_dir, f"{seg_id}.mp4")

    if kind == "clip":
        if frames is None:
            frames = max(1, int(round(duration_s * config["video"]["fps"])))
        render_clip(visual["src"], out_mp4, config, frames, darken=visual.get("darken", 0.0))
        return out_mp4

    if kind == "anim":  # a Flow clip, then a slow-zoom hold on its last frame (see render_anim)
        if frames is None:
            frames = max(1, int(round(duration_s * config["video"]["fps"])))
        render_anim(visual["src"], out_mp4, config, frames, overlay_png=visual.get("overlay"),
                    bias_x=visual.get("bias_x", 0.5), bias_y=visual.get("bias_y", 0.5))
        return out_mp4

    if kind in ("portrait", "bg"):
        make_image_canvas(visual["src"], canvas_png, config, bias_y=visual.get("bias_y", 0.35),
                           darken=visual.get("darken", 0.15), bias_x=visual.get("bias_x", 0.5),
                           fill=visual.get("fill", False))
    elif kind == "quote":
        make_quote_canvas(text_for_card, canvas_png, config, bg_image=visual.get("bg"),
                           label=visual.get("label"), style="quote", scale=visual.get("scale", 1.0))
    elif kind == "chapter":
        make_quote_canvas(text_for_card, canvas_png, config, bg_image=visual.get("bg"),
                           label=visual.get("label"), style="chapter")
    else:
        raise ValueError(f"unknown visual kind: {kind}")

    # parallax only for real photos (portrait/bg), never text cards; depth is read off the
    # canvas itself, so it lines up with the pixels that move -- see _parallax_setup
    # optional real-3D camera move ("move": push|drift|rise) built from this canvas; if it fails the
    # shot quietly falls back to the parallax drift below
    frames_dir = None
    if (visual.get("move") and kind in ("portrait", "bg") and config["render"].get("engine") == "cv2"
            and (config["render"].get("photo3d") or {}).get("enabled", True)):
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
        import photo3d
        nfr = frames or max(1, int(round(duration_s * config["video"]["fps"])))
        fd = os.path.join(cache_dir, f"{seg_id}.3d")
        if photo3d.render(canvas_png, fd, nfr, config["video"]["width"], config["video"]["height"], visual["move"],
                          direction=visual.get("move_dir", 1), base_w=Image.open(canvas_png).width / CANVAS_SCALE):
            frames_dir = fd
    try:
        render_kenburns(canvas_png, out_mp4, duration_s, config, motion=visual.get("motion", "zoom_in"), frames=frames,
                        overlay_png=visual.get("overlay"),
                        parallax_src=canvas_png if kind in ("portrait", "bg") and visual.get("parallax", True) else None,
                        frames_dir=frames_dir)
    finally:
        if frames_dir:
            import shutil
            shutil.rmtree(frames_dir, ignore_errors=True)
    return out_mp4


def _latin(config, size):
    # Noto Sans Tamil has no Latin letters; the English timeline/labels need their own face
    return ImageFont.truetype(config["text"].get("font_latin", "C:/Windows/Fonts/seguisb.ttf"), size)


def make_overlay(out_png: str, config: dict, stages: list, active: int | None, tag: str | None = None,
                 note: str | None = None):
    """Full-frame transparent layer: a story-timeline bar along the bottom edge
    with the current stage lit in the accent colour (earlier stages half-lit,
    later ones dim), plus an optional honesty chip top-left -- "LEGEND",
    "TEMPLE TRADITION", "HISTORICAL TRADITION" -- so a legend is never shown
    as if it were documented history."""
    w, h = config["video"]["width"], config["video"]["height"]
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    accent = _hex(config["theme"]["accent"])
    if stages:
        bar_h = int(h * 0.052)
        top = h - bar_h
        grad = Image.new("RGBA", (w, bar_h + 30), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grad)
        for y in range(bar_h + 30):
            gd.line([(0, y), (w, y)], fill=(0, 0, 0, int(200 * min(1, y / 30))))
        img.alpha_composite(grad, (0, top - 30))
        f = _latin(config, int(bar_h * 0.36))
        seg = w / len(stages)
        for i, name in enumerate(stages):
            cx = seg * i + seg / 2
            if active is not None and i == active:
                col, dot = accent + (255,), 9
            elif active is not None and i < active:
                col, dot = (235, 225, 205, 170), 5
            else:
                col, dot = (235, 225, 205, 85), 5
            if i:
                d.line([(seg * i - seg / 2 + 14, top + bar_h * 0.22), (cx - 14, top + bar_h * 0.22)],
                       fill=(235, 225, 205, 170 if active is not None and i <= active else 60), width=2)
            d.ellipse([cx - dot, top + bar_h * 0.22 - dot, cx + dot, top + bar_h * 0.22 + dot], fill=col)
            # a Tamil stage name ("நாதமுனிகள்") needs the Tamil face; the Latin one draws it as boxes
            fn = _font(config, "bold", int(bar_h * 0.36)) if any("஀" <= ch <= "௿" for ch in name) else f
            tw = d.textbbox((0, 0), name, font=fn)[2]
            d.text((cx - tw / 2, top + bar_h * 0.38), name, font=fn, fill=col)
    if tag:
        tamil = any("஀" <= ch <= "௿" for ch in tag)  # e.g. "கோயில் மரபு"
        f = _font(config, "bold", int(h * 0.026)) if tamil else _latin(config, int(h * 0.024))
        bb = d.textbbox((0, 0), tag, font=f)
        x, y, px, py = int(w * 0.03), int(h * 0.045), 16, 9
        d.rounded_rectangle([x, y, x + bb[2] + 2 * px, y + bb[3] + 2 * py], radius=8,
                            fill=(0, 0, 0, 150), outline=accent + (255,), width=2)
        d.text((x + px, y + py - bb[1] // 2), tag, font=f, fill=accent + (255,))
    if note:
        # a second, quieter chip under the honesty chip: "Illustrative painting", or where a photo really is
        tamil = any(0x0B80 <= ord(ch) <= 0x0BFF for ch in note)
        f = _font(config, "regular", int(h * 0.024)) if tamil else _latin(config, int(h * 0.022))
        bb = d.textbbox((0, 0), note, font=f)
        x, px, py = int(w * 0.03), 14, 8
        y = int(h * 0.045) + (int(h * 0.026) + 2 * 9 + 14 + 12 if tag else 0)
        d.rounded_rectangle([x, y, x + bb[2] + 2 * px, y + bb[3] + 2 * py], radius=8,
                            fill=(0, 0, 0, 130), outline=(235, 225, 205, 170), width=1)
        d.text((x + px, y + py - bb[1] // 2), note, font=f, fill=(245, 235, 215, 255))
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    img.save(out_png)
