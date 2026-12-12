"""Builds <photo folder>/review.html: every photo, grouped by chapter folder, numbered,
with its licence/author from credits.csv — for the user to approve/reject before a render.
Opens locally in any browser (relative image paths, no server needed).

    .venv\\Scripts\\python tools\\review_gallery.py "output/Photos of Uppiliappan" "உப்பிலியப்பன் – படங்கள்"
"""
import csv
import html
import os
import sys


def main(folder, title):
    credits = {}
    cpath = os.path.join(folder, "credits.csv")
    if os.path.exists(cpath):
        with open(cpath, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                credits[r["file"]] = r
    sections, total = [], 0
    for sub in sorted(d for d in os.listdir(folder) if os.path.isdir(os.path.join(folder, d)) and not d.startswith("_")):
        files = sorted(f for f in os.listdir(os.path.join(folder, sub)) if f.lower().endswith((".jpg", ".jpeg", ".png")))
        if not files:
            continue
        cards = []
        for f in files:
            total += 1
            c = credits.get(f, {})
            cap = html.escape(c.get("commons_title", f)[5:] if c else f)
            lic = html.escape(f"{c.get('license', '')} · {c.get('author', '')}"[:90]) if c else ""
            cards.append(f'<figure><a href="{sub}/{html.escape(f)}" target="_blank"><img loading="lazy" src="{sub}/{html.escape(f)}"></a>'
                         f'<figcaption><b>#{total}</b> {html.escape(f)}<br><span>{cap}</span><br><i>{lic}</i></figcaption></figure>')
        sections.append(f'<h2>{html.escape(sub)} <small>({len(files)})</small></h2><div class="grid">{"".join(cards)}</div>')
    page = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>
:root{{--bg:#111;--fg:#eee;--mute:#aaa;--card:#1c1c1c;--accent:#d4af37}}
body{{margin:0;padding:16px;background:var(--bg);color:var(--fg);font-family:system-ui,'Noto Sans Tamil',sans-serif}}
h1{{color:var(--accent)}} h2{{border-bottom:1px solid #333;padding-bottom:4px;margin-top:32px}} small{{color:var(--mute)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}}
figure{{margin:0;background:var(--card);border-radius:8px;overflow:hidden}}
img{{width:100%;height:180px;object-fit:cover;display:block}}
figcaption{{padding:6px 8px;font-size:12px;line-height:1.35;word-break:break-word}} figcaption span{{color:var(--mute)}} i{{color:#888}}
</style></head><body><h1>{html.escape(title)}</h1>
<p>{total} photos. Click a photo to see it full size. Tell Claude the <b>#numbers</b> to remove (or to keep), then the video gets made.</p>
{"".join(sections)}</body></html>"""
    out = os.path.join(folder, "review.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"{out}: {total} photos")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "Photos")
