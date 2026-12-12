"""Writes output/<slug>/youtube.txt: title, description (with source
attribution for the teaching quoted), tags, upload checklist -- pasted by
hand into YouTube Studio, same as the Polish channel.
"""
import os


def write(brief: dict, config: dict, out_dir: str):
    title = brief["title"]
    desc_lines = [brief.get("description", "").strip()]
    source = brief.get("source")
    if source:
        desc_lines.append("")
        desc_lines.append(f"மூலம் / Source: {source}")
    music_credit = brief.get("music_credit")
    if music_credit:
        desc_lines.append(f"இசை / Music: {music_credit}")
    photo_credits = brief.get("photo_credits")
    if photo_credits:
        desc_lines.append("")
        desc_lines.append("படங்கள் / Photos:")
        for c in photo_credits:
            desc_lines.append(f"- {c}")
    desc_lines.append("")
    name_ta, name = config["channel_name_ta"], config["channel_name"]
    desc_lines.append(f"சேனல்: {name_ta}" if name_ta == name else f"சேனல்: {name_ta} ({name})")

    tags = brief.get("tags", [])

    lines = []
    lines.append("TITLE:")
    lines.append(title)
    lines.append("")
    lines.append("DESCRIPTION:")
    lines.extend(desc_lines)
    lines.append("")
    lines.append("TAGS:")
    lines.append(", ".join(tags))
    lines.append("")
    lines.append("CHECKLIST:")
    lines.append("- [ ] Captions: upload the .ta.srt, language Tamil")
    lines.append("- [ ] Category: People & Blogs (or Education if scripture-explainer)")
    lines.append("- [ ] Not made for kids")
    lines.append("- [ ] Synthetic-content box ticked (AI voice + generated visuals)")
    lines.append("- [ ] Thumbnail uploaded")
    lines.append("- [ ] defaultLanguage / defaultAudioLanguage: ta")

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "youtube.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
