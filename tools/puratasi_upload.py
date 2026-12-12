"""SEO upload files for the Puratasi film + 5 Shorts (run after rendering).

    .venv\\Scripts\\python tools\\puratasi_upload.py
"""
import json
import os
import subprocess

LINK = "[PASTE PURATASI 15-MIN VIDEO LINK HERE]"
OUTRO = """இப்படிப்பட்ட கோயில் வரலாறுகள்,
சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய…

எங்கள் சேனலை Subscribe செய்யுங்கள்!

ஒவ்வொரு கோயிலும் ஒரு கதை."""

FILM_TITLES = [
    "புரட்டாசி ஏன் பெருமாளுக்கு சிறப்பு? 4 ரகசியங்கள் 🙏 சனிக்கிழமை பூஜை, மாவிளக்கு | Purattasi 2026",
    "புரட்டாசியில் அசைவம் ஏன் கூடாது? அறிவியல் + ஆன்மீக காரணங்கள் | Purattasi Month Secrets",
    "புரட்டாசி சனிக்கிழமை வீட்டில் பூஜை செய்வது எப்படி? மாவிளக்கு, தளிகை | Purattasi Saturday",
    "திருப்பதி உண்டியலின் ரகசியம் + புரட்டாசி மகிமை | பெருமாள் கதைகள் | Govinda Govinda",
]
TAGS = ["புரட்டாசி", "புரட்டாசி மாதம்", "புரட்டாசி சனிக்கிழமை", "புரட்டாசி சனிக்கிழமை பூஜை", "புரட்டாசி விரதம்",
        "புரட்டாசி அசைவம்", "மாவிளக்கு", "மாவிளக்கு செய்வது எப்படி", "தளிகை", "பெருமாள்", "வெங்கடேசர்", "திருப்பதி",
        "ஏழுமலையான்", "கோவிந்தா", "ஓம் நமோ வேங்கடேசாய", "Purattasi", "Purattasi 2026", "Purattasi Saturday",
        "Purattasi month", "Puratasi", "Perumal", "Venkateswara", "Tirupati", "Govinda", "Maavilakku"]
HASH = ("#புரட்டாசி #Purattasi #Purattasi2026 #புரட்டாசிசனிக்கிழமை #PurattasiSaturday #பெருமாள் #Perumal "
        "#கோவிந்தா #Govinda #திருப்பதி #Tirupati #மாவிளக்கு #Venkateswara #ஓம்நமோவேங்கடேசாய #Aanmeegam")
CHAPTER_IDS = {"c00": "இந்த மாதம் ஏன் தமிழ்நாடே மாறுகிறது", "c01": "புரட்டாசி என்றால் என்ன?", "c02": "4 பழங்கால காரணங்கள்",
               "c03": "கதை: களிமண் பூக்களை ஏற்ற பெருமாள்", "c04": "கதை: சீனிவாசர், பத்மாவதி, குபேரன் கடன்",
               "c05": "அறிவியல் மற்றும் நடைமுறைக் காரணங்கள்", "c06": "புரட்டாசியில் சொல்ல வேண்டிய மந்திரங்கள்",
               "c07": "பெருமாளுக்கு படைக்க வேண்டியவை", "c08": "வீட்டில் புரட்டாசி சனிக்கிழமை பூஜை", "c09": "நிறைவு பிரார்த்தனை"}
SHORT_META = {
    "puratasi-short-1": ("புரட்டாசியில் அசைவம் ஏன் இல்லை? 😱 பெருமாளின் புனித மாதம் | Purattasi #Shorts",
                         "லட்சக்கணக்கான குடும்பங்கள் ஒரு மாதம் முழுவதும் அசைவம் சாப்பிடாதது ஏன்? புரட்டாசி – பெருமாளின் மாதம். 🙏",
                         "இந்த சனிக்கிழமை விளக்கேற்றுவீர்களா? 🪔 \"கோவிந்தா\" என்று கமெண்ட் செய்யுங்கள் 👇", "Fri Oct 2, evening (with the main video)"),
    "puratasi-short-2": ("புரட்டாசி சிறப்புக்கு 4 பழங்கால காரணங்கள் 🔱 3-வது தெரியுமா? | Purattasi #Shorts",
                         "புரட்டாசி புனிதமானதற்கு ஒரு காரணம் அல்ல… நான்கு! 🔱",
                         "இந்த 4 காரணங்களில் உங்களுக்கு எது புதியது? 👇", "Sun Oct 4"),
    "puratasi-short-3": ("புரட்டாசி சைவ மாதத்தின் பின்னால் உள்ள அறிவியல் 🌿 | Purattasi Science #Shorts",
                         "புரட்டாசியில் சைவம் சாப்பிடுவதற்கு நம் முன்னோர்களுக்கு நடைமுறைக் காரணம் இருந்தது! 🌿",
                         "நம்பிக்கையும் அறிவும் – உங்கள் கருத்து என்ன? 👇", "Tue Oct 6"),
    "puratasi-short-4": ("பெருமாள் அருள் பெற புரட்டாசியில் இதைச் சொல்லுங்கள் 🙏 ஓம் நமோ வேங்கடேசாய #Shorts",
                         "நீண்ட ஸ்லோகங்கள் வேண்டாம். இந்தப் புரட்டாசியில் இந்த மந்திரங்கள் போதும்! 🙏 சேவ் செய்து ஒவ்வொரு சனிக்கிழமையும் சொல்லுங்கள்.",
                         "கமெண்டில் \"ஓம் நமோ வேங்கடேசாய\" என்று எழுதுங்கள் 🙏👇", "Sat Oct 3, morning"),
    "puratasi-short-5": ("புரட்டாசியில் பெருமாளுக்கு என்ன படைக்கலாம்? 🪔 மாவிளக்கு, தளிகை | Purattasi #Shorts",
                         "இந்தப் புரட்டாசியில் பெருமாளுக்கு என்ன படைக்க வேண்டும்? துளசி, மாவிளக்கு, தளிகை… 🪔",
                         "இந்த சனிக்கிழமை நீங்கள் என்ன படைக்கப் போகிறீர்கள்? 👇", "Fri Oct 9, evening"),
}


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def mmss(s):
    s = int(s)
    return f"{s // 60}:{s % 60:02d}"


def film(slug="puratasi-perumal", art="AI உருவாக்கிய ஓவியங்கள் (Google Flow)"):
    b = json.load(open(f"briefs/{slug}.json", encoding="utf-8"))
    t, chapters = dur("assets/brand/ascension_bumper.mp4"), [("0:00", "புரட்டாசி ரகசியங்கள் – தொடக்கம்")]
    for c in b["cues"]:
        if c["id"] in CHAPTER_IDS and c["id"] != "c00":
            chapters.append((mmss(t), CHAPTER_IDS[c["id"]]))
        t += dur(f"work/{slug}/segments/{c['id']}.mp4")
    total = dur(f"output/{slug}/{slug}.mp4")
    tags = ", ".join(TAGS)
    txt = f"""TITLE (recommended, {len(FILM_TITLES[0])} chars):
{FILM_TITLES[0]}

ALTERNATE TITLES (A/B test with YouTube 'Test & compare' if available):
""" + "\n".join(f"- {x} ({len(x)} chars)" for x in FILM_TITLES[1:]) + f"""

DESCRIPTION:
புரட்டாசி மாதம் ஏன் பெருமாளுக்கு மிகவும் சிறப்பு? 🙏 புரட்டாசியில் அசைவம் ஏன் சாப்பிடக்கூடாது? புரட்டாசி சனிக்கிழமை வீட்டில் பூஜை செய்வது எப்படி? மாவிளக்கு, தளிகை, சொல்ல வேண்டிய மந்திரங்கள் – அனைத்தும் இந்த ஒரே வீடியோவில்!

புரட்டாசி மாதத்தில் லட்சக்கணக்கான பக்தர்கள் ஏன் விரதம் இருக்கிறார்கள், அசைவம் தவிர்க்கிறார்கள், பெருமாளை வழிபடுகிறார்கள்? இந்த வீடியோவில்: 4 பழங்கால காரணங்கள், இரண்டு அழகான புராணக் கதைகள் (களிமண் பூக்களை ஏற்ற பெருமாள், குபேரன் கடன் – திருப்பதி உண்டியலின் ரகசியம்), அறிவியல் மற்றும் நடைமுறைக் காரணங்கள், சொல்ல வேண்டிய மந்திரங்கள், பெருமாளுக்கு படைக்க வேண்டியவை, வீட்டிலேயே புரட்டாசி சனிக்கிழமை பூஜை செய்யும் முறை. கோவிந்தா கோவிந்தா! 🪔

Why is the Tamil month of Purattasi (Puratasi, Sep–Oct) so special for Lord Perumal / Venkateswara? Reasons from tradition, two beautiful stories, the practical and seasonal side of the vegetarian month, mantras to chant, what to offer, and a simple Purattasi Saturday pooja at home.

⏱️ CHAPTERS
""" + "\n".join(f"{a} {n}" for a, n in chapters) + f"""

⚠️ விரதம் இருப்பதற்கு முன், உடல்நலப் பிரச்சினை இருந்தால் மருத்துவரிடம் ஆலோசனை பெறுங்கள்.

{OUTRO}

ℹ️ AI குரல் மற்றும் {art}. Legends and beliefs are presented as tradition.

{HASH}

TAGS ({len(tags)} chars):
{tags}

PINNED COMMENT (post it yourself, then Pin):
இந்த ஆண்டு எந்த புரட்டாசி சனிக்கிழமை விரதம் இருக்கிறீர்கள்? 🙏 கமெண்டில் "கோவிந்தா" என்று எழுதுங்கள் 👇

UPLOAD SETTINGS:
- Video: {slug}.mp4 (1920x1080, {mmss(total)}) | Thumbnail: {slug}.thumb.jpg | Subtitles: {slug}.ta.srt
- Language: Tamil | Category: Education (or People & Blogs) | Audience: Not made for kids
- Altered or synthetic content: YES (AI voice; images: {art})
- End screen (last 20 s): Subscribe + "Best for viewer" video. Cards at 4:30 and 9:30 to the Shorts playlist.

PUBLISH PLAN (from your brief; searches peak the day before each Puratasi Saturday):
- Fri Oct 2, evening: this video + Short 1
- Sat Oct 3, morning: Short 4 (mantras)
- Sun Oct 4: Short 2 | Tue Oct 6: Short 3 | Fri Oct 9, evening: Short 5
- Share the video and Short 4 in family / temple WhatsApp groups on Friday evenings.
- Reply to every comment in the first 2 hours – early engagement is what pushes a video into recommendations.
"""
    open(f"output/{slug}/youtube_upload.txt", "w", encoding="utf-8").write(txt)
    print(f"{slug}: {mmss(total)}, title {len(FILM_TITLES[0])}, tags {len(tags)}, {len(chapters)} chapters")


def shorts(suffix="", art="AI உருவாக்கிய ஓவியங்கள் (Google Flow)"):
    for base, (title, hook, pin, when) in SHORT_META.items():
        slug = base + suffix
        mp4 = f"output/{slug}/{slug}.mp4"
        if not os.path.exists(mp4):
            continue
        tags = ", ".join(TAGS[:14] + ["Shorts"])
        txt = f"""TITLE ({len(title)} chars):
{title}

DESCRIPTION:
{hook}

▶️ முழு வீடியோ – புரட்டாசி ரகசியங்கள் (15 நிமிடம்):
{LINK}

{OUTRO}

ℹ️ AI குரல் மற்றும் {art}.

#Shorts {HASH}

TAGS ({len(tags)} chars):
{tags}

PINNED COMMENT (post it yourself, then Pin):
{pin}
🔱 முழு வீடியோ 👉 {LINK}

POST ON: {when}
LINK IT: YouTube Studio -> Content -> Shorts -> this Short -> Details -> "Related video" -> the 15-min Puratasi video -> Save.

UPLOAD SETTINGS:
- Video: {slug}.mp4 (vertical, {dur(mp4):.0f}s) | Cover: {slug}.thumb.jpg | Subtitles: {slug}.ta.srt
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES
"""
        open(f"output/{slug}/youtube_upload.txt", "w", encoding="utf-8").write(txt)
        print(f"{slug}: title {len(title)}, {dur(mp4):.0f}s")


if __name__ == "__main__":
    film()
    shorts()
    film("puratasi-perumal-illustrated", "இந்தச் சேனலுக்காக வரையப்பட்ட ஓவியங்கள்")
    shorts("-illustrated", "இந்தச் சேனலுக்காக வரையப்பட்ட ஓவியங்கள்")
