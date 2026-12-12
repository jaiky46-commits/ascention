"""Writes output/<slug>/youtube_upload.txt for the Sarangapani long-form + 3 Shorts:
title, description (chapters for the long one, full-video link for Shorts), tags,
hashtags, pinned comment, upload settings. Run after rendering.

    .venv\\Scripts\\python tools\\sp_upload.py
"""
import html
import json
import re
import subprocess

from pipeline.ledger import Ledger

LONG_LINK = "[PASTE SARANGAPANI 15-MIN VIDEO LINK HERE]"
KUMB_LINK = "[PASTE KUMBESWARAR 15-MIN VIDEO LINK HERE]"
CHANNEL = "Ascension – The Sacred Journey"


def duration(slug):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          f"output/{slug}/{slug}.mp4"], capture_output=True, text=True).stdout.strip()
    return float(out) if out else 0.0


def grouped_credits(b):
    groups = {}
    ai = False
    for line in b["photo_credits"][1:]:
        parts = [x.strip() for x in html.unescape(line).split(" -- ")]
        if len(parts) != 3:
            ai = ai or "AI-generated" in line
            continue
        author, lic, url = parts
        name = url.rsplit("File:", 1)[-1].replace("_", " ")
        groups.setdefault((author, lic), []).append(name)
    out = []
    for (author, lic), names in groups.items():
        out.append(f"• {author} ({lic}): " + "; ".join(names))
    return out, ai


def write(slug, title_note, desc_top, hashtags, pinned, tip, synth, link_block):
    b = json.load(open(f"briefs/{slug}.json", encoding="utf-8"))
    creds, ai = grouped_credits(b)
    desc = (desc_top + "\n\n" + link_block + f"\n\n🔔 {CHANNEL} சேனலை SUBSCRIBE செய்யுங்கள் – ஒவ்வொரு வாரமும் ஒரு புனிதப் பயணம்!\n\n"
            "ℹ️ AI குரல் (Microsoft neural TTS). புராணங்களும் மரபுக் கதைகளும் அவ்வாறே சொல்லப்பட்டுள்ளன. "
            "🎵 இசை: இந்தச் சேனலுக்காக உருவாக்கப்பட்ட தம்புரா பாணி ஒலி.\n"
            "📷 Photos: Wikimedia Commons (commons.wikimedia.org), cropped/resized. Licences: CC BY-SA 4.0/3.0 "
            "(creativecommons.org/licenses/by-sa/4.0), CC BY 2.0, CC0, public domain:\n" + "\n".join(creds)
            + ("\nLegend / sky / nature scenes are AI-generated art, not photographs." if ai else "")
            + "\n\n" + " ".join(hashtags))
    desc = re.sub(r"[<>]", "", desc)
    assert len(hashtags) <= 15, slug
    tags = ", ".join(b["tags"])
    assert len(tags) <= 500, (slug, len(tags))
    secs = duration(slug)
    out = f"""TITLE:
{b['title']}

DESCRIPTION:
{desc}

TAGS:
{tags}

PINNED COMMENT (post it yourself, then Pin):
{pinned}

TIP: {tip}

UPLOAD SETTINGS:
- Video: {slug}.mp4 ({int(secs // 60)}:{int(secs % 60):02d})
- Thumbnail: {slug}.thumb.jpg
- Subtitles: {slug}.ta.srt (Tamil)
- Language: Tamil | Audience: Not made for kids | Comments: ON
- Altered or synthetic content: YES ({synth})
{title_note}"""
    open(f"output/{slug}/youtube_upload.txt", "w", encoding="utf-8").write(out)
    print(f"{slug}: title {len(b['title'])} | desc {len(desc)} | tags {len(tags)} | hashtags {len(hashtags)} | {secs:.0f}s"
          + ("  <-- DESCRIPTION TOO LONG" if len(desc) > 5000 else ""))


def chapters(slug, bump=5.2):
    b = json.load(open(f"briefs/{slug}.json", encoding="utf-8"))
    L = Ledger(f"work/{slug}/tts_index.json")
    t, starts = 0.0, {}
    for c in b["cues"]:
        starts[c["id"]] = t
        t += L.get({"kind": "tts", "id": c["id"], "text": c["text"], "voice": b["voice"],
                    "rate": b["rate"], "pitch": b["pitch"]})["meta"]["duration_s"]

    def ts(cid):
        s = 0 if cid == "p01" else int(starts[cid] + bump)
        return f"{s // 60}:{s % 60:02d}"
    rows = [("p01", "மர்மம்: 11 பாசுரங்கள், 4000 பாடல்கள் / Intro"), ("p07", "அதிசயம் 1 – வானை முட்டும் ராஜகோபுரம்"),
            ("p13", "அதிசயம் 2 – தாமரையில் பிறந்த கோமளவல்லித் தாயார்"), ("p19", "அதிசயம் 3 – சாரங்க வில்லேந்திய ஆராவமுதன்"),
            ("p25", "அதிசயம் 4 – கல்லில் ஓடும் தேர் (தேர் வடிவக் கருவறை)"), ("p33", "அதிசயம் 5 – ஆறு மாத வாசல்கள்"),
            ("p38", "அதிசயம் 6 – பிரம்மாண்டத் தேர் & ஒரு நெகிழ்ச்சியான கதை"), ("p44", "அதிசயம் 7 – நாதமுனிகளும் 4000 பாசுரங்களும்"),
            ("p54", "திவ்ய தேசப் பெருமை"), ("p57", "தரிசனக் குறிப்புகள்"), ("p60b", "7 அதிசயங்கள் – நினைவூட்டல்"),
            ("p61", "நிறைவுச் சிந்தனை – சிறு தொடக்கம்")]
    return "\n".join(f"{ts(cid)} {label}" for cid, label in rows)


SHORT_LINK = f"▶️ சாரங்கபாணி கோயிலின் 7 அதிசயங்கள் – முழு 15 நிமிட வீடியோ / Full video:\n{LONG_LINK}"
SHORT_TIP_LINK = ("After the 15-min video is uploaded: paste its link in the two placeholders, then YouTube Studio -> "
                  "Content -> Shorts -> this Short -> Details -> Related video -> pick the Sarangapani 15-min video -> Save.")

write("sarangapani-temple",
      "- Thumbnail text: '7 அதிசயங்கள்!' on the golden gopuram\n- Add an end screen: 'Subscribe' + 'Best for viewer' video (the Kumbeswarar video)\n",
      "ஆயிரம் ஆண்டுகளுக்கு முன், ஒரு கோயிலில் ஒலித்த 11 பாசுரங்கள், காணாமல் போன 4000 பாடல்களை மீட்டுத் தந்தன. அந்தக் கோயில் – கும்பகோணம் ஸ்ரீ சாரங்கபாணி கோயில்! 😱\n\n"
      "தேர் வடிவில் கல்லில் செதுக்கிய கருவறை, ஆறு மாதம் மட்டுமே திறக்கும் வாசல்கள், தாமரையில் பிறந்த கோமளவல்லித் தாயார், பக்தனுக்காக எழ முயன்ற ஆராவமுதன் – சாரங்கபாணி கோயிலின் 7 அதிசயங்கள். கடைசி வரை பாருங்கள்! 🙏\n\n"
      "🕉️ அத்தியாயங்கள் / Chapters\n" + chapters("sarangapani-temple") + "\n\n"
      "The 7 wonders of Sri Sarangapani Temple, Kumbakonam (Divya Desam): the 12-tier Rajagopuram, Komalavalli Thayar born in a lotus, "
      "Aravamudhan who holds the Saranga bow, the chariot-shaped stone sanctum, the Uttarayana & Dakshinayana gates, the giant temple car, "
      "and how Nathamuni recovered the 4000 Divya Prabandham after hearing 11 verses here.\n\n"
      "💬 உங்களுக்குப் பிடித்த அதிசயம் எது? 1 முதல் 7 வரை – கமெண்டில் எண்ணைச் சொல்லுங்கள்!",
      ["#சாரங்கபாணி", "#கும்பகோணம்", "#திவ்யதேசம்", "#SarangapaniTemple", "#Kumbakonam", "#DivyaDesam",
       "#OmNamoNarayanaya", "#பெருமாள்", "#TamilNaduTemples", "#TempleHistory"],
      f"🔱 உங்களுக்குப் பிடித்த அதிசயம் எது? 1️⃣–7️⃣ கமெண்டில் சொல்லுங்கள்!\n🛕 முந்தைய வீடியோ – ஆதி கும்பேஸ்வரர் கோயில் 👉 {KUMB_LINK}",
      "Post on a Saturday (Perumal's day) – especially in Purattasi, when Vishnu-temple searches peak. Reply to the '1-7' comments in the first hour.",
      "AI voice + AI legend illustrations",
      f"▶️ முந்தைய வீடியோ – ஆதி கும்பேஸ்வரர் கோயில், கும்பகோணம் பிறந்த கதை:\n{KUMB_LINK}")

write("sarangapani-gate-short", SHORT_TIP_LINK,
      "6 மாதம் மட்டுமே திறக்கும் கோயில் வாசல்! 😱 தை முதல் ஆனி வரை உத்தராயண வாசல், ஆடி முதல் மார்கழி வரை தட்சிணாயன வாசல் – சூரியனின் பயணத்தோடு மாறும் கும்பகோணம் சாரங்கபாணி கோயில் வாசல்கள். 👇 இப்போது எந்த வாசல் திறந்திருக்கும்? கமெண்டில் சொல்லுங்கள்!",
      ["#Shorts", "#சாரங்கபாணி", "#OmNamoNarayanaya", "#கும்பகோணம்", "#Kumbakonam", "#SarangapaniTemple", "#திவ்யதேசம்",
       "#DivyaDesam", "#பெருமாள்", "#Perumal", "#TamilNaduTemples", "#TempleSecrets", "#Uttarayanam", "#Purattasi", "#TamilShorts"],
      f"இப்போது எந்த வாசல் திறந்திருக்கும் – உத்தராயணமா, தட்சிணாயனமா? 👇\n🔱 7 அதிசயங்கள் – முழு வீடியோ 👉 {LONG_LINK}",
      SHORT_TIP_LINK, "AI voice + AI sky art", SHORT_LINK)

write("sarangapani-stone-chariot-short", SHORT_TIP_LINK,
      "நகராத தேர்! 🛕 கும்பகோணம் சாரங்கபாணி கோயிலின் கருவறையே ஒரு தேர் – கல்லில் செதுக்கிய சக்கரங்கள், இழுத்துச் செல்லும் கல் யானைகள். திருமால் வைகுண்டத்திலிருந்து தேரில் இறங்கி வந்த புராணம், கல்லில்!",
      ["#Shorts", "#TempleArchitecture", "#OmNamoNarayanaya", "#சாரங்கபாணி", "#கும்பகோணம்", "#Kumbakonam", "#SarangapaniTemple",
       "#AncientIndia", "#IncredibleIndia", "#கோயில்சிற்பம்", "#DivyaDesam", "#TamilNaduTemples", "#StoneCarving", "#பெருமாள்", "#TamilShorts"],
      f"இதுபோல தேர் வடிவக் கருவறை உள்ள வேறு கோயில் தெரியுமா? 👇 கமெண்டில் சொல்லுங்கள்!\n🔱 7 அதிசயங்கள் – முழு வீடியோ 👉 {LONG_LINK}",
      SHORT_TIP_LINK, "AI voice", SHORT_LINK)

write("sarangapani-4000-songs-short", SHORT_TIP_LINK,
      "11 பாடல்கள் கேட்டு, காணாமல் போன 4000 பாடல்களை மீட்ட மகான்! 🙏 கும்பகோணம் சாரங்கபாணி கோயிலில் நாதமுனிகள் கேட்ட 'ஆராவமுதே' – 'ஆயிரத்துள் இப்பத்தும்' என்ற ஒரு வரி, நாலாயிர திவ்யப் பிரபந்தத்தின் மீட்புக்கு வழி வகுத்த கதை.",
      ["#Shorts", "#நாலாயிரதிவ்யப்பிரபந்தம்", "#OmNamoNarayanaya", "#நாதமுனிகள்", "#நம்மாழ்வார்", "#ஆழ்வார்கள்", "#DivyaPrabandham",
       "#Alvars", "#சாரங்கபாணி", "#கும்பகோணம்", "#Kumbakonam", "#TamilLiterature", "#SriVaishnavam", "#பெருமாள்", "#TamilShorts"],
      f"இந்தக் கதை உங்களுக்கு முன்பே தெரியுமா? 🙏 உங்களுக்குப் பிடித்த பாசுரம் எது? 👇\n🔱 முழுக் கதை – 15 நிமிட வீடியோ 👉 {LONG_LINK}",
      SHORT_TIP_LINK, "AI voice + AI sky art", SHORT_LINK)
