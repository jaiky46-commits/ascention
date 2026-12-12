"""Writes youtube_upload.txt for the Nageswaraswamy long-form + 4 Shorts (title,
alternates, description with chapters, SEO keywords, tags, hashtags, pinned comment,
community post, end screen, upload settings). Run after rendering.

    .venv\\Scripts\\python tools\\ng_upload.py
"""
import html
import json
import re
import subprocess

from pipeline.ledger import Ledger

LONG = "nageswaraswamy-temple"
LONG_LINK = "[PASTE NAGESWARASWAMY 15-MIN VIDEO LINK HERE]"
CHANNEL = "Ascension – The Sacred Journey"

ALT_TITLES = [
    "1100 ஆண்டு சோழர் கோயில் | நாகேஸ்வரசுவாமி கோயில், கும்பகோணம் | Nageswaraswamy Temple – Chola Heritage",
    "Nageswaraswamy Temple, Kumbakonam | One of the Earliest Surviving Chola Temples (Tamil, English subs)",
    "நாகேஸ்வரசுவாமி கோயில் | சோழர்களின் தொடக்க காலக் கலை | Kumbakonam Chola Temple Documentary",
    "The 9th-Century Chola Temple of Kumbakonam | Nageswaraswamy Temple | Tamil Documentary",
    "மனித உயரச் சோழர் சிற்பங்கள் | நாகேஸ்வரசுவாமி கோயில் கும்பகோணம் | Chola Sculpture",
    "Kudanthai Keezhkottam | நாகேஸ்வரசுவாமி கோயில் வரலாறு, மரபுக் கதைகள் | Kumbakonam Temples",
    "சித்திரையில் சூரிய ஒளி – உண்மை என்ன? | நாகேஸ்வரசுவாமி கோயில், கும்பகோணம்",
    "A Stone Chariot, Life-Size Sculptures & a Sun Tradition | Nageswaraswamy Temple Kumbakonam",
    "ஆதித்த சோழன் கட்டிய கோயில் | நாகேஸ்வரசுவாமி கோயில் | South Indian Temple Architecture",
    "Inside a 1,100-Year-Old Shiva Temple | Nageswaraswamy Temple, Kumbakonam, Tamil Nadu",
]
SEO_KEYWORDS = [
    "Nageswaraswamy Temple", "Nageswaraswamy Temple Kumbakonam", "Kumbakonam temples", "Chola temples",
    "Tamil Nadu temples", "Ancient Indian temples", "Shiva temples", "Kumbakonam", "Tamil temple architecture",
    "South Indian temple architecture", "Aditya Chola", "early Chola architecture", "Chola sculpture",
    "Kudanthai Keezhkottam", "Paadal Petra Sthalam", "Nageswaran kovil", "Chithirai sun temple",
    "Mahamaham temples", "Tamil temple documentary", "Indian heritage documentary",
]


def dur(slug):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          f"output/{slug}/{slug}.mp4"], capture_output=True, text=True).stdout.strip()
    return float(out) if out else 0.0


def credits(b):
    groups, extra = {}, []
    for line in b["photo_credits"][1:]:
        parts = [x.strip() for x in html.unescape(line).split(" -- ")]
        if len(parts) == 3:
            name = parts[2].rsplit("File:", 1)[-1].replace("_", " ")
            groups.setdefault((parts[0], parts[1]), []).append(name)
        else:
            extra.append(line)
    return [f"• {a} ({l}): " + "; ".join(n) for (a, l), n in groups.items()] + extra


def chapters():
    b = json.load(open(f"briefs/{LONG}.json", encoding="utf-8"))
    L = Ledger(f"work/{LONG}/tts_index.json")
    t, starts = 0.0, {}
    for c in b["cues"]:
        starts[c["id"]] = t
        t += L.get({"kind": "tts", "id": c["id"], "text": c["text"], "voice": b["voice"], "rate": b["rate"],
                    "pitch": b["pitch"]})["meta"]["duration_s"]
    rows = [("a01", "அறிமுகம் / Opening"), ("b00", "கோபுரம் / The Gopuram"), ("c00", "சோழர்களின் தொடக்கம் / The Chola connection"),
            ("d00", "கல்லில் உயிர் – சிற்பங்கள் / Sculptures"), ("e00", "உள்ளே / Entering the temple"), ("f00", "மண்டபம் / The Mandapam"),
            ("g00", "கல் தேர் – தனித்துவக் கட்டடக் கலை / Unique architecture"), ("h00", "நாகேஸ்வரர் / The Shiva shrine"),
            ("i00", "மரபுக் கதைகள் / Temple legends"), ("j00", "சித்திரைச் சூரியன் – எது உண்மை? / The Chithirai sun"),
            ("k00", "நிறைவு / Closing")]
    out = []
    for cid, label in rows:
        s = 0 if cid == "a01" else int(starts[cid] + 5.2)
        out.append(f"{s // 60}:{s % 60:02d} {label}")
    return "\n".join(out)


def write(slug, desc_top, hashtags, pinned, extra, synth):
    b = json.load(open(f"briefs/{slug}.json", encoding="utf-8"))
    desc = (desc_top + f"\n\n🔔 {CHANNEL} – இந்தியாவின் பழம்பெரும் கோயில்களுக்குள் ஒரு பயணம். Subscribe for more journeys into India's ancient temples.\n\n"
            "ℹ️ தமிழ் விவரணை, ஆங்கில வசனங்கள் (Tamil narration, English subtitles). AI voice (Microsoft neural TTS). "
            "வரலாறு, ஆய்வாளர் கருத்து, மரபு ஆகியவை தனித்தனியாகக் குறிப்பிடப்பட்டுள்ளன. 🎵 Music: original tanpura-style drone made for this channel.\n"
            "📚 Sources: Tamil Nadu HR&CE; J.C. Harle (1958); R.K.K. Rajarajan (2008); Wikipedia 'Nageswaraswamy Temple' and its references.\n"
            "📷 Photos: Wikimedia Commons (cropped/resized; CC BY-SA 4.0/3.0, CC BY 2.0):\n" + "\n".join(credits(b))
            + "\n\n" + " ".join(hashtags))
    desc = re.sub(r"[<>]", "", desc)
    tags = ", ".join(dict.fromkeys(b["tags"] + extra.get("more_tags", [])))
    assert len(hashtags) <= 15 and len(tags) <= 500, (slug, len(tags))
    secs = dur(slug)
    body = f"TITLE:\n{b['title']}\n\n"
    if "alts" in extra:
        body += "ALTERNATE TITLES:\n" + "\n".join(f"{i}. {t}" for i, t in enumerate(extra["alts"], 1)) + "\n\n"
    body += f"DESCRIPTION:\n{desc}\n\nTAGS:\n{tags}\n\n"
    if "seo" in extra:
        body += "SEO KEYWORDS:\n" + ", ".join(extra["seo"]) + "\n\n"
    body += f"PINNED COMMENT (post it yourself, then Pin):\n{pinned}\n\n"
    for k in ("community", "endscreen", "tip"):
        if k in extra:
            body += f"{k.upper()}:\n{extra[k]}\n\n"
    body += (f"UPLOAD SETTINGS:\n- Video: {slug}.mp4 ({int(secs // 60)}:{int(secs % 60):02d})\n- Thumbnail: {slug}.thumb.jpg\n"
             f"- Subtitles: upload BOTH {slug}.ta.srt (Tamil) and {slug}.en.srt (English)\n"
             "- Video language: Tamil | Audience: Not made for kids | Comments: ON\n"
             f"- Altered or synthetic content: YES ({synth})\n")
    open(f"output/{slug}/youtube_upload.txt", "w", encoding="utf-8").write(body)
    print(f"{slug}: title {len(b['title'])} | desc {len(desc)} | tags {len(tags)} | hashtags {len(hashtags)} | {secs:.0f}s"
          + ("  <-- DESC TOO LONG" if len(desc) > 5000 else ""))


SHORT_LINK = f"▶️ முழு 15 நிமிட ஆவணப்படம் / Full 15-min documentary:\n{LONG_LINK}"
SHORT_TIP = ("After the long video is uploaded: paste its link in the placeholders, then YouTube Studio -> Content -> Shorts -> "
             "this Short -> Details -> Related video -> the Nageswaraswamy 15-min video -> Save.")

if __name__ == "__main__":
    write(LONG,
          "கும்பகோணத்தின் பரபரப்பான தெருக்களுக்கு நடுவே, 1100 ஆண்டுகளுக்கும் மேலான ஒரு சோழர் கோயில் – ஸ்ரீ நாகேஸ்வரசுவாமி கோயில். "
          "Nageswaraswamy Temple, Kumbakonam – one of the earliest surviving Chola temples (9th century, Aditya Chola I).\n\n"
          "மனித உயரச் சிற்பங்கள், குதிரைகள் இழுக்கும் கல் தேர், ஒரு காலத்தில் கல்வி மையமாக இருந்ததைச் சொல்லும் கல்வெட்டுகள், நாகேஸ்வரர் மரபுக் கதைகள், "
          "சித்திரைச் சூரிய ஒளி – எது வரலாறு, எது மரபு என்று தெளிவாகப் பிரித்துச் சொல்லும் ஒரு பயணம்.\n\n"
          "🕉️ அத்தியாயங்கள் / Chapters\n" + chapters() + "\n\n"
          "A cinematic journey through Nageswaraswamy Temple (Kudanthai Keezhkottam), Kumbakonam, Tamil Nadu: the Nayak-period gopurams, "
          "the 9th-century Chola stone shrine counted by art historian J.C. Harle among the four early Chola temples still standing, "
          "life-size sculptures scholars suggest may portray donors or royalty, inscriptions recording that the temple was a centre of learning, "
          "the chariot-shaped Nataraja shrine, the Nageswarar legends, and an honest look at the Chithirai sunlight tradition.\n\n"
          "🛕 Also on the channel: Adi Kumbeswarar Temple and Sri Sarangapani Temple, Kumbakonam.",
          ["#NageswaraswamyTemple", "#Kumbakonam", "#CholaTemples", "#கும்பகோணம்", "#நாகேஸ்வரசுவாமிகோயில்", "#சோழர்", "#TamilNaduTemples",
           "#ShivaTemple", "#AncientIndia", "#TempleArchitecture", "#IndianHeritage", "#OmNamahShivaya", "#TamilDocumentary",
           "#SouthIndianTemples", "#Ascension"],
          "🛕 நீங்கள் நாகேஸ்வரசுவாமி கோயிலுக்குச் சென்றிருக்கிறீர்களா? உங்களுக்கு மிகவும் பிடித்த பகுதி எது – சிற்பங்களா, கல் தேரா, மரபுக் கதைகளா? 👇\n"
          "Have you visited? Which part moved you most – the sculptures, the stone chariot, or the legends?\n"
          "☀️ சித்திரையில் அந்தச் சூரிய ஒளியைப் பார்த்தவர்கள், உங்கள் அனுபவத்தைப் பகிருங்கள்!",
          {"alts": ALT_TITLES, "seo": SEO_KEYWORDS,
           "more_tags": ["Nageswaran temple", "Kudanthai Keezhkottam", "Aditya Chola", "Chola sculpture", "Paadal Petra Sthalam"],
           "community": "🛕 புதிய ஆவணப்படம் / New documentary: நாகேஸ்வரசுவாமி கோயில், கும்பகோணம்.\n"
                        "1100 ஆண்டுகளுக்கும் மேலான ஒரு சோழர் கோயில். மனித உயரச் சிற்பங்கள். ஒரு கல் தேர். ஒரு சூரிய மரபு – எது வரலாறு, எது நம்பிக்கை?\n"
                        "A 9th-century Chola temple hidden in Kumbakonam. Tamil narration, English subtitles.\n"
                        f"▶️ {LONG_LINK}\n(Attach the thumbnail image to the post.)",
           "endscreen": "Last 20 s (from the 'Until the next sacred journey' card): Subscribe button (left) + 'Best for viewer' video (right) "
                        "+ the Sarangapani 15-min video as a second video element.",
           "tip": "Post on a Monday (Shiva's day) or on Pradosham, early evening IST. Pin the comment above and reply to early comments."},
          "AI voice + AI sky/water illustrations")

    TAGS_SH = ["Nageswaraswamy Temple Kumbakonam", "Chola temple", "Kumbakonam temples"]
    write("nageswaraswamy-hidden-temple-short",
          "கும்பகோணத்தின் பரபரப்பான தெருக்களுக்கு நடுவே, 1100 ஆண்டுச் சோழர் கோயில்! 🛕 உயர்ந்த கோபுரங்கள் நாயக்கர் காலம்; அதற்குப் பின்னால், "
          "9-ஆம் நூற்றாண்டில் ஆதித்த சோழன் காலத்துக் கற்கோயில். A Chola temple over 1,100 years old, hidden in Kumbakonam.\n\n" + SHORT_LINK,
          ["#Shorts", "#Kumbakonam", "#CholaTemples", "#கும்பகோணம்", "#சோழர்", "#NageswaraswamyTemple", "#TamilNaduTemples", "#AncientIndia",
           "#IndianHeritage", "#TempleArchitecture", "#ShivaTemple", "#OmNamahShivaya", "#TamilShorts", "#HistoryShorts", "#Ascension"],
          f"இந்தக் கோயிலுக்குச் சென்றிருக்கிறீர்களா? 🛕👇\n▶️ முழு ஆவணப்படம்: {LONG_LINK}",
          {"more_tags": TAGS_SH, "tip": SHORT_TIP}, "AI voice")
    write("nageswaraswamy-sculptures-short",
          "இந்த முகங்களை உற்றுப் பாருங்கள் 👀 1100 ஆண்டுகளுக்கு முன் செதுக்கப்பட்ட மனித உயரச் சோழர் சிற்பங்கள் – இவர்கள் யார்? கொடையாளர்களா? இளவரசிகளா? "
          "Life-size Chola sculptures at Nageswaraswamy Temple, Kumbakonam – who are they?\n\n" + SHORT_LINK,
          ["#Shorts", "#CholaSculpture", "#AncientIndia", "#சோழர்சிற்பங்கள்", "#கும்பகோணம்", "#Kumbakonam", "#NageswaraswamyTemple", "#IndianArt",
           "#StoneCarving", "#TempleArt", "#IndianHeritage", "#ArtHistory", "#TamilNaduTemples", "#TamilShorts", "#Ascension"],
          f"இவர்கள் யார் என்று நீங்கள் நினைக்கிறீர்கள்? 👇 Who do you think they are?\n▶️ முழு ஆவணப்படம்: {LONG_LINK}",
          {"more_tags": TAGS_SH + ["Chola sculpture", "Indian art history"], "tip": SHORT_TIP}, "AI voice")
    write("nageswaraswamy-legend-short",
          "உலகைத் தாங்கும் ஆதிசேஷன் சோர்ந்தபோது… 🐍 கும்பகோணம் நாகேஸ்வரசுவாமி கோயிலின் மரபுக் கதை – இறைவன் ஏன் நாகேஸ்வரர்? "
          "The legend behind the name Nageswarar (told as temple tradition).\n\n" + SHORT_LINK,
          ["#Shorts", "#Nageswarar", "#OmNamahShivaya", "#ஆதிசேஷன்", "#நாகேஸ்வரர்", "#சிவன்", "#Shiva", "#HinduMythology", "#TempleLegends",
           "#கும்பகோணம்", "#Kumbakonam", "#NageswaraswamyTemple", "#TamilNaduTemples", "#TamilShorts", "#Ascension"],
          f"இந்தக் கதை உங்களுக்கு முன்பே தெரியுமா? 🐍🙏 👇\n▶️ முழு ஆவணப்படம்: {LONG_LINK}",
          {"more_tags": TAGS_SH + ["Adisesha", "Naga dosha temples"], "tip": SHORT_TIP}, "AI voice + AI sky/water art")
    write("nageswaraswamy-chithirai-sun-short",
          "சித்திரையில் சூரிய ஒளி கருவறைக்குள் நுழைகிறதா? ☀️ நாகேஸ்வரசுவாமி கோயிலின் சூரிய மரபு – எது உறுதி, எது நம்பிக்கை? "
          "Does sunlight really enter the sanctum in Chithirai? An honest look.\n\n" + SHORT_LINK,
          ["#Shorts", "#Chithirai", "#TempleMystery", "#சித்திரை", "#சூரியஒளி", "#கும்பகோணம்", "#Kumbakonam", "#NageswaraswamyTemple",
           "#AncientIndia", "#TempleArchitecture", "#ShivaTemple", "#OmNamahShivaya", "#TamilNaduTemples", "#TamilShorts", "#Ascension"],
          f"நீங்கள் அந்த ஒளியைப் பார்த்திருக்கிறீர்களா? ☀️ எந்த நாளில்? 👇\n▶️ முழு ஆவணப்படம்: {LONG_LINK}",
          {"more_tags": TAGS_SH + ["Chithirai sun temple", "temple sun alignment"], "tip": SHORT_TIP}, "AI voice + AI sky art")
