"""Thumbnail generator matching the reference genre's look (see start.md):
a dramatic portrait, a dark gradient up from the bottom, bold Tamil
headline text, small accent rule, channel name chip.

Headline/kicker text uses `text.font_display` -- Noto Serif Tamil Bold for
the "Ascension -- The Sacred Journey" channel (the channel's own look; the
earlier Baloo Thambi 2 choice mimicked a different channel's thumbnails and
was dropped). A variable font there is set to its ExtraBold instance; a
static font is used as-is.
"""
import os

from PIL import Image, ImageDraw, ImageFont

from .visuals import _cover_crop, _wrap, _hex, _font


def _display_font(config: dict, size: int, variation: str = "ExtraBold"):
    path = config["text"].get("font_display")
    if not path:
        return _font(config, "bold", size)
    font = ImageFont.truetype(path, size)
    try:
        font.set_variation_by_name(variation)
    except (AttributeError, OSError, ValueError):
        pass  # static (non-variable) font file dropped in as a replacement -- use as-is
    return font


def make_thumbnail(portrait_path: str, headline: str, out_path: str, config: dict, kicker: str | None = None):
    w, h = 1280, 720
    theme = config["theme"]
    img = Image.open(portrait_path).convert("RGB")
    img = _cover_crop(img, w, h, bias_y=0.15)

    gradient = Image.new("L", (1, h), 0)
    for y in range(h):
        frac = max(0.0, (y - h * 0.35) / (h * 0.65))
        gradient.putpixel((0, y), int(255 * min(1.0, frac) * 0.85))
    gradient = gradient.resize((w, h))
    black = Image.new("RGB", (w, h), (0, 0, 0))
    img = Image.composite(black, img, gradient)

    draw = ImageDraw.Draw(img, "RGBA")
    accent = _hex(theme["accent"])
    ink = (255, 255, 255)

    title_font = _display_font(config, 92)
    lines = _wrap(draw, headline, title_font, int(w * 0.9))[:3]
    line_h = 100
    total_h = line_h * len(lines)
    y_title = h - total_h - 60
    y_rule = y_title - 38
    y_kicker = y_rule - 54

    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=title_font)
        lw = bbox[2] - bbox[0]
        x = (w - lw) / 2
        for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
            draw.text((x + dx, y_title + dy), line, font=title_font, fill=(0, 0, 0, 220))
        draw.text((x, y_title), line, font=title_font, fill=ink)
        y_title += line_h

    rule_w = 140
    draw.rectangle([(w - rule_w) / 2, y_rule, (w + rule_w) / 2, y_rule + 8], fill=accent)

    if kicker:
        kicker_font = _display_font(config, 38, variation="Bold")
        bbox = draw.textbbox((0, 0), kicker, font=kicker_font)
        kw = bbox[2] - bbox[0]
        # dark stroke so the accent-coloured kicker stays legible over busy photos
        draw.text(((w - kw) / 2, y_kicker), kicker, font=kicker_font, fill=accent,
                  stroke_width=3, stroke_fill=(0, 0, 0, 230))

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.convert("RGB").save(out_path, quality=92)


def make_shorts_cover(portrait_path: str, headline: str, out_path: str, config: dict, kicker: str | None = None,
                       bias_x: float = 0.5, bias_y: float = 0.15):
    """Vertical (Shorts) cover: same portrait+gradient+headline shape as
    make_thumbnail, but sized to the Shorts canvas and pushed toward vivid
    and bold on purpose -- a warm colour wash instead of a flat dark
    gradient, a filled accent badge instead of small kicker text, and a
    thick accent-coloured stroke on the headline instead of a black one.
    Bottom ~20% of the frame is left clear of text since that's where the
    Shorts player's own like/comment/share UI sits during playback."""
    w, h = config["video"]["width"], config["video"]["height"]
    theme = config["theme"]
    pop = _hex(theme.get("accent_bold", theme["accent"]))
    accent = _hex(theme["accent"])
    bg_dark = _hex(theme["bg_dark"])

    img = Image.open(portrait_path).convert("RGB")
    img = _cover_crop(img, w, h, bias_y=bias_y, bias_x=bias_x)

    # warm colour wash for punch, applied before the legibility gradient
    wash = Image.new("RGB", (w, h), pop)
    img = Image.blend(img, wash, 0.09)

    gradient = Image.new("L", (1, h), 0)
    for y in range(h):
        frac = max(0.0, (y - h * 0.12) / (h * 0.88))
        gradient.putpixel((0, y), int(255 * min(1.0, frac) * 0.85))
    gradient = gradient.resize((w, h))
    black = Image.new("RGB", (w, h), (0, 0, 0))
    img = Image.composite(black, img, gradient)

    draw = ImageDraw.Draw(img, "RGBA")
    ink = (255, 255, 255)

    # shrink-to-fit: a single long Tamil word (no space to wrap on) can still
    # come out wider than the canvas at the starting size -- _wrap accepts an
    # overlong lone word rather than drop it (see visuals._wrap), so without
    # this loop that word renders past both edges instead of just wrapping.
    title_size = int(w * 0.115)
    max_text_w = int(w * 0.86)
    min_title_size = int(w * 0.05)
    while True:
        title_font = _display_font(config, title_size)
        lines = _wrap(draw, headline, title_font, max_text_w)[:4]
        widest = max(draw.textbbox((0, 0), line, font=title_font)[2] for line in lines)
        if widest <= max_text_w or title_size <= min_title_size:
            break
        title_size = int(title_size * 0.9)
    line_h = int(title_size * 1.18)
    total_h = line_h * len(lines)

    y_bottom = int(h * 0.80)  # keep clear of the player's bottom UI rail
    y_title = y_bottom - total_h
    y_rule = y_title - int(title_size * 0.42)
    y_kicker = y_rule - int(title_size * 0.62)

    stroke_w = max(3, int(title_size * 0.06))
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=title_font)
        lw = bbox[2] - bbox[0]
        x = (w - lw) / 2
        draw.text((x, y_title), line, font=title_font, fill=ink, stroke_width=stroke_w, stroke_fill=pop)
        y_title += line_h

    rule_w = int(w * 0.16)
    draw.rectangle([(w - rule_w) / 2, y_rule, (w + rule_w) / 2, y_rule + int(title_size * 0.09)], fill=accent)

    if kicker:
        kicker_font = _display_font(config, int(title_size * 0.34))
        bbox = draw.textbbox((0, 0), kicker, font=kicker_font)
        kw, kh = bbox[2] - bbox[0], bbox[3] - bbox[1]
        pad_x, pad_y = int(kh * 0.9), int(kh * 0.5)
        badge_w, badge_h = kw + pad_x * 2, kh + pad_y * 2
        badge_x0 = (w - badge_w) / 2
        badge_y0 = y_kicker - badge_h
        radius = int(badge_h * 0.3)
        try:
            draw.rounded_rectangle([badge_x0, badge_y0, badge_x0 + badge_w, badge_y0 + badge_h],
                                    radius=radius, fill=pop)
        except AttributeError:
            draw.rectangle([badge_x0, badge_y0, badge_x0 + badge_w, badge_y0 + badge_h], fill=pop)
        draw.text((badge_x0 + pad_x, badge_y0 + pad_y - bbox[1]), kicker, font=kicker_font, fill=bg_dark)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.convert("RGB").save(out_path, quality=92)


def make_zone_thumbnail(image_path: str, zones: dict, out_path: str, config: dict, size=(1280, 720),
                        brand: str = "ASCENSION", bias_x: float = 0.5, bias_y: float = 0.35):
    """Three-zone thumbnail (channel standard from the user's 2026-10-04 reference, modelled on the top
    Tamil temple channels): a question/benefit line at the top, the subject's name huge in the centre in
    saturated gold, and the payoff below it, all with a heavy black outline over cinematic devotional art,
    plus a small brand mark top-right. `zones` = {"top": ..., "center": ..., "bottom": ...}.
    Works for 1280x720 thumbnails and 1080x1920 Shorts covers (zone positions scale with the frame).
    The payoff line must promise only what the video delivers (no misleading "relief" promises)."""
    w, h = size
    img = Image.open(image_path).convert("RGB")
    img = _cover_crop(img, w, h, bias_y=bias_y, bias_x=bias_x) if "bias_x" in _cover_crop.__code__.co_varnames \
        else _cover_crop(img, w, h, bias_y=bias_y)
    # darken top and bottom bands so the text reads on any picture; keep the middle of the art bright
    shade = Image.new("L", (1, h), 0)
    for y in range(h):
        f = y / h
        a = max(0.0, 0.32 - f) / 0.32 * 0.78 + max(0.0, f - 0.52) / 0.48 * 0.88
        shade.putpixel((0, y), int(255 * min(a, 0.9)))
    img = Image.composite(Image.new("RGB", (w, h), (0, 0, 0)), img, shade.resize((w, h)))
    d = ImageDraw.Draw(img, "RGBA")
    gold, white = (255, 205, 40), (255, 255, 255)
    vertical = h > w

    def fit(text, start, max_w, font_fn):
        s = start
        while s > 20:
            f = font_fn(s)
            if d.textbbox((0, 0), text, font=f)[2] <= max_w:
                return f
            s -= 4
        return font_fn(20)

    def draw_lines(text, y, start_size, color, stroke, max_lines, font_fn, width=0.92):
        f = font_fn(start_size)
        lines = _wrap(d, text, f, int(w * width))
        if len(lines) > max_lines:  # shrink until it fits the allowed number of lines
            s = start_size
            while len(lines) > max_lines and s > 24:
                s -= 4
                f = font_fn(s)
                lines = _wrap(d, text, f, int(w * width))
        lh = int(f.size * 1.18)
        for ln in lines:
            lw = d.textbbox((0, 0), ln, font=f)[2]
            d.text(((w - lw) / 2, y), ln, font=f, fill=color, stroke_width=stroke, stroke_fill=(0, 0, 0))
            y += lh
        return y

    bold = lambda s: _font(config, "bold", s)  # noqa: E731  heavy Noto Sans Tamil Bold, like the reference
    if zones.get("top"):
        draw_lines(zones["top"], int(h * (0.05 if vertical else 0.045)), int(w * (0.075 if vertical else 0.05)),
                   white, max(4, w // 220), 2, bold, width=0.72 if not vertical else 0.86)  # clear of the brand mark
    if zones.get("center"):
        f = fit(zones["center"], int(w * (0.2 if vertical else 0.15)), int(w * 0.94), bold)
        ch = d.textbbox((0, 0), zones["center"], font=f)
        cy = int(h * (0.5 if vertical else 0.42)) - (ch[3] - ch[1]) // 2
        cw = ch[2] - ch[0]
        d.text(((w - cw) / 2, cy), zones["center"], font=f, fill=gold, stroke_width=max(8, w // 110), stroke_fill=(0, 0, 0))
        y_after = cy + ch[3] + int(h * 0.02)
    else:
        y_after = int(h * 0.6)
    if zones.get("bottom"):
        draw_lines(zones["bottom"], max(y_after, int(h * (0.62 if vertical else 0.66))), int(w * (0.07 if vertical else 0.048)),
                   white, max(4, w // 220), 2, bold)
    if brand:  # small brand mark, top-right
        try:
            bf = ImageFont.truetype(os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "palab.ttf"), max(18, w // 48))
        except OSError:
            bf = _font(config, "bold", max(18, w // 48))
        bw = d.textbbox((0, 0), brand, font=bf)[2]
        x, y = w - bw - int(w * 0.03), int(h * (0.015 if vertical else 0.025))
        d.text((x, y), brand, font=bf, fill=gold + (235,), stroke_width=2, stroke_fill=(0, 0, 0))
        d.rectangle([x, y + bf.size + 6, x + bw, y + bf.size + 9], fill=gold + (220,))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.convert("RGB").save(out_path, quality=92)
