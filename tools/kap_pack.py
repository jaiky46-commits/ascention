"""Writes UPLOAD_PACK.txt for the long video (titles, description with REAL chapters, tags, pinned comment, thumbnail prompt)."""
import json, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = r"D:\Claude Project\63 Nayanmars\kapaleeswarar"
U = json.load(open(EP + r"\_units_aligned.json", encoding="utf-8"))
brief = json.load(open(f"{ROOT}\\briefs\\kapaleeswarar-poompavai.json", encoding="utf-8"))
def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
IDUR = 0.0   # v2: voice and music start together at 0:00, no intro offset
acc, mid_t = 0.0, 1e9
for c in brief["cues"]:
    acc += dur(c["audio_file"])
    if c["id"] == brief["mid_intro"]["after_cue"]:
        mid_t = acc; break
bump = dur(os.path.join(ROOT, brief["mid_intro"]["src"]))
def stamp(unit):
    t = U[unit]["start"] + IDUR + (bump if U[unit]["start"] >= mid_t else 0.0)
    return "%d:%02d" % (int(t // 60), int(t % 60))
CH = [(0, "மயிலாப்பூர் அதிகாலை | Mylapore at dawn"), (14, "ஏன் கபாலீஸ்வரர்? | Brahma's skull"),
      (27, "ஏன் மயிலாப்பூர்? | The peahen legend"), (37, "முருகன் சன்னதி | The Murugan shrine"),
      (49, "சிவநேசரும் பூம்பாவையும் | The merchant and his daughter"), (70, "பாம்பு தீண்டல் | The snakebite"),
      (82, "சாம்பல் கலயம் | The pot of ashes"), (95, "ஞானசம்பந்தர் வருகை | Sambandar arrives"),
      (116, "பூம்பாவைப் பதிகம் | The song begins"), (134, "அறுபத்துமூவர் | The sixty-three Nayanmars"),
      (163, "பத்தாவது பாடல் | The tenth verse"), (170, "கலயம் வெடித்தது | The pot bursts"),
      (192, "சம்பந்தரின் முடிவு | Sambandar's choice"), (208, "இன்றைய கோயில் | The temple today"),
      (219, "ஏன் இந்தக் கதை? | Why it still matters")]
chapters = "\n".join(("0:00 " if u is None else stamp(u) + " ") + name for u, name in CH)

DESC = f"""சாம்பல் கலயத்துக்குள் என்ன இருந்தது? மயிலாப்பூர் கபாலீஸ்வரர் கோயிலின் ரகசியம்: பெயர், மயில், மண்டை ஓடு, முருகன் சன்னதி, பூம்பாவை.
Kapaleeswarar Temple, Mylapore, Chennai: why Shiva is called Kapaleeswarar, why it is Mylapore, the Murugan shrine, and the story of Poompavai and Thirugnanasambandar.

மயிலாப்பூர் கபாலீஸ்வரர் கோயிலில் ஒரு தந்தை, தன் மகளின் சாம்பலை ஒரு மண் கலயத்தில் ஆண்டுக்கணக்காகக் காத்து வைத்தார். ஏன் அதை ஆற்றில் கரைக்கவில்லை? ஏனென்றால் ஒரு சபதம். ஒருநாள் ஒரு சிறுவன் ஊருக்கு வந்தான்.

கபாலீஸ்வரர் என்ற பெயரின் பின்னணி (மரபுக் கதை: பிரம்மனின் ஐந்தாவது தலை), உமையம்மை மயிலாக வழிபட்ட மயிலாப்பூர், முருகன் சன்னதி, பூம்பாவைப் பதிகம், அறுபத்துமூவர் திருவிழா, பத்துப் பாடல்கள்: எல்லாம் இந்த ஒரே வீடியோவில்.

முக்கிய தலைப்புகள்:
• கபாலீஸ்வரர் பெயர் ஏன்? பிரம்மனின் ஐந்தாவது தலை
• மயிலாப்பூர் பெயர் ஏன்? மயிலாக உமையம்மை
• கபாலீஸ்வரர் கோயிலில் முருகன் சன்னதி
• சிவநேசச் செட்டியார் மற்றும் பூம்பாவை
• திருஞானசம்பந்தரின் பூம்பாவைப் பதிகம்
• அறுபத்துமூவர் திருவிழா, பங்குனி
• கடற்கரைக் கோயில் முதல் இன்றைய கோயில் வரை

நேரக் குறிப்புகள் | Chapters:
{chapters}

கோயில் குறிப்பு: மயிலாப்பூர், சென்னை. பங்குனி மாதத்தில் அறுபத்துமூவர் திருவிழா மாடவீதிகளில் நடைபெறும். கோயில் நேரம் மற்றும் திருவிழா நாட்களை கோயில் அறிவிப்பில் சரிபார்த்துக்கொள்ளுங்கள்.

👉 Subscribe செய்யுங்கள் | Like | Comment | Share. Ascension – The Sacred Journey: தமிழ்க் கோயில்களின் கதைகள், தொடர்ந்து.
உங்கள் ஊர் கோயிலில் இதுபோன்ற ஒரு கதை இருந்தால், Comment-ல் சொல்லுங்கள்.

Keywords: kapaleeswarar temple, mylapore kapaleeswarar temple, poompavai story, poompavai pathigam, thirugnanasambandar, sivanesa chettiar, arubathumoovar festival, 63 nayanmars, mylapore panguni festival, murugan shrine kapaleeswarar, chennai temples, shiva temple tamil

#Kapaleeswarar #Mylapore #KapaleeswararTemple #Poompavai #Thirugnanasambandar #Nayanmars #Arubathumoovar #ChennaiTemples #TamilTemples #ShivaTemple #Tevaram #Panguni #Murugan #AscensionTheSacredJourney #TamilSpiritual

குறிப்பு: கதைகள் தமிழ் சைவ மரபு, தேவாரம், கோயில் வழக்குகளை அடிப்படையாகக் கொண்டவை; மரபுக் கதைகள் "மரபு" என்றே சொல்லப்படுகின்றன. குரல், இசை, படங்கள் (தஞ்சாவூர் பாணி ஓவியங்கள்) AI மூலம் உருவாக்கப்பட்டவை. Voice, music and paintings are AI generated.
"""

TAGS = ("tamil temple, temples, ascension the sacred journey, ascension tamil, kapaleeswarar temple, mylapore kapaleeswarar temple, "
        "kapaleeswarar temple story, mylapore temple, poompavai story, poompavai pathigam, thirugnanasambandar, sambandar story, "
        "sivanesa chettiar, 63 nayanmars, arubathumoovar festival, mylapore history, chennai temples, tamilnadu temples, "
        "famous temples in tamilnadu, lord shiva temple tamil, temple documentary tamil, kovil varalaru, tamil spiritual, "
        "murugan shrine kapaleeswarar, கபாலீஸ்வரர் கோயில், மயிலாப்பூர்")
TITLES = [
 "கபாலீஸ்வரர் கோயில் கலயத்தில் என்ன நடந்தது? 😱 மயிலாப்பூர் ரகசியம் | Kapaleeswarar Temple",
 "மயிலாப்பூர் கபாலீஸ்வரர்: மண்டை ஓடு, மயில், முருகன், பூம்பாவை | Kapaleeswarar Temple Story",
 "பூம்பாவை கலயத்தில் என்ன இருந்தது? மயிலாப்பூர் கபாலீஸ்வரர் கோயில் | Poompavai Mylapore",
]
PINNED = ("கலயம் வெடித்த அந்த நொடியில், நீங்கள் எதை எதிர்பார்த்தீர்கள்? 🤔 மரபு கதையா? பக்தி அற்புதமா? Comment-ல் சொல்லுங்கள்!\n"
          "▶️ பதிலைச் சுருக்கமாக Short-ல் பாருங்கள்: இந்த வீடியோவின் Related Short (கலயத்தில் என்ன?!)")
THUMB = """THUMBNAIL (long video) - same hook as Short 1, different picture (title/thumbnail pairing rule)

FLOW IMAGE PROMPT (16:9, paste into Flow, then drop it in Flow\\clean as thumb_pot.png)
No watermark. Thanjavur painting style with thick gold-leaf relief and inlaid gems, ONE sacred object in extreme close-up: a sealed clay pot, filling most of the frame, a single glowing hairline crack across its belly with a thread of warm golden light escaping, a few grains of ash drifting up, a tiny oil-lamp flame reflected on the clay. Vivid gold, marigold and kumkum red against a dark indigo, softly blurred temple-mandapa background with out-of-focus lamps. The lower-middle of the frame is simple and dark so text can sit there. Dramatic, frozen mid-moment, mysterious and reverent. No people, no text, 16:9.

BACKUP PROMPT (if the first comes out cluttered)
No watermark. Thanjavur painting style, gold-leaf relief: extreme close-up of a boy-saint's hands holding golden cymbals, mid-strike, a burst of golden light between them, dark blurred temple background with lamps, vivid gold and kumkum red, lower-middle left simple, no text, 16:9.

TEXT (put on by our cover tool, not by Flow)
- Orange badge, top-left: KAPALEESWARAR TEMPLE
- Hook, 2-4 words, orange with white outline, ending ?!: கலயத்தில் என்ன?!   (alternates: சாம்பலில் என்ன?!   |   10 பாடல்கள்?!)
- Never show the girl alive, never show the bursting pot.
"""
out = f"{EP}\\UPLOAD_PACK_long_video.txt"
n = len(DESC)
with open(out, "w", encoding="utf-8") as f:
    f.write("KAPALEESWARAR - POOMPAVAI (LONG VIDEO) - UPLOAD PACK\nUpload by hand in YouTube Studio: tick 'altered/synthetic content', category Education, audience 'not made for kids',\n"
            "language Tamil. Upload kapaleeswarar-poompavai-final.ta.srt (Tamil) and .en.srt (English) as caption tracks.\nRelated Short(s): set this video as the Related video on both Shorts.\n\n")
    f.write("=" * 60 + "\nTITLES (<=100 chars; pick one)\n")
    for i, t in enumerate(TITLES, 1):
        f.write(f"{i}. {t}   [{len(t)}]\n")
    f.write("RECOMMENDED: 1\n\n" + "=" * 60 + "\nDESCRIPTION (paste as is)\n\n" + DESC + "\n" + "=" * 60 +
            f"\nTAGS ({len(TAGS.split(', '))} tags, {len(TAGS)} chars)\n{TAGS}\n\n" + "=" * 60 + "\nPINNED COMMENT\n" + PINNED + "\n\n" + "=" * 60 + "\n" + THUMB)
print("description chars:", n, "| tags:", len(TAGS.split(", ")), len(TAGS), "| title lens:", [len(t) for t in TITLES])
print(chapters)
