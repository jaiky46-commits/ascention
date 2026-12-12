"""English subtitles for both Shorts + UPLOAD_PACK_shorts.txt (titles, description, tags, pinned comment, cover, related video)."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kap_en import EN
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = r"D:\Claude Project\63 Nayanmars\kapaleeswarar"
OUT = r"C:\Users\Radhika\Kapaleeswarar_final\shorts"
U = json.load(open(EP + r"\_units_aligned.json", encoding="utf-8"))
by_text = {u["text"]: i for i, u in enumerate(U)}


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)


def fmt(t):
    t = max(0.0, t)
    return "%02d:%02d:%02d,%03d" % (int(t // 3600), int(t % 3600 // 60), int(t % 60), int(round((t % 1) * 1000)) % 1000)


for n in (1, 2):
    b = json.load(open(f"{ROOT}\\briefs\\kapaleeswarar-short-{n}.json", encoding="utf-8"))
    t0, items = 0.0, []
    for c in b["cues"]:
        for s in c["sentences"]:
            i = by_text.get(s["text"])
            if i is None:
                continue
            items.append([t0 + s["offset_s"], t0 + s["offset_s"] + s["duration_s"] + 0.15, re.sub(r",$", "...", EN[i])])
        if c["id"] == "s99":
            items.append([t0, t0 + 3.2, "The full story is in the linked video."])
        t0 += dur(c["audio_file"])
    lines = []
    for k, (a, e, txt) in enumerate(items, 1):
        if k < len(items):
            e = min(e, items[k][0] - 0.02)
        lines.append(f"{k}\n{fmt(a)} --> {fmt(e)}\n{txt}\n")
    open(f"{OUT}\\kapaleeswarar-short-{n}.en.srt", "w", encoding="utf-8").write("\n".join(lines))
    print(f"short {n}: {len(items)} english lines, {t0:.1f} s")

old = open(EP + r"\short1_UPLOAD_PACK.txt", encoding="utf-8").read()
d1 = old[old.index("DESCRIPTION (paste as is)") + len("DESCRIPTION (paste as is)"):old.index("TAGS (26")]
d1 = re.sub(r"-{10,}", "", d1).strip()
D2 = """கையில் மண்டை ஓடு... ஏன்? மயிலாப்பூர் கபாலீஸ்வரர் கோயிலின் பெயரில் ஒளிந்திருக்கும் ரகசியம். இந்த Short ஒரு கேள்வியை மட்டும் கேட்கிறது. அதற்கான முழுப் பதிலை, இணைக்கப்பட்டுள்ள நீண்ட வீடியோவில் பாருங்கள்.
Why is Shiva called Kapaleeswarar at the Mylapore temple in Chennai? A tradition about Brahma's fifth head and a skull that would not leave his hand.

மயிலாப்பூர் கபாலீஸ்வரர் கோயில் சென்னையின் மிகப் பழமையான சிவன் கோயில்களில் ஒன்று. இந்தக் கோயிலுக்குள் மூன்று ரகசியங்கள் உண்டு: ஒரு பெயரின் ரகசியம், ஒரு மயிலின் ரகசியம், ஒரு மண்டை ஓட்டின் ரகசியம். இந்த Short மூன்றாவது ரகசியத்தின் தொடக்கத்தை மட்டும் சொல்கிறது.

இந்த Short-ல் நீங்கள் கேட்பது:
• கபாலம் என்றால் மண்டை ஓடு
• பிரம்மனுக்கு ஐந்து தலைகள் இருந்தன, படைப்புத் தொழிலால் ஆணவம் வந்தது
• சிவபெருமான் பிரம்மனின் ஐந்தாவது தலையைக் கிள்ளி எறிந்தார் (மரபுக் கதை)
• அந்த மண்டை ஓடு அவர் கையை விட்டு நீங்கவில்லை, அது அவர் பிச்சைப் பாத்திரமாயிற்று
• உலகங்களின் தலைவன், அந்தச் சுமையுடன் அலைந்தார்

முழு வீடியோவில் நீங்கள் அறிவது:
• அந்தச் சுமை எங்கே இறங்கியது? கபாலீஸ்வரர் என்ற பெயர் எப்படி வந்தது?
• ஊருக்கு மயிலாப்பூர் என்று ஏன் பெயர்? மயிலாக உமையம்மை
• கோயிலில் முருகனுக்கு ஏன் தனிச் சன்னதி?
• பூம்பாவை, திருஞானசம்பந்தர், அறுபத்துமூவர் திருவிழா

The Kapaleeswarar Temple in Mylapore is one of the oldest Shiva temples in Chennai. This Short tells only the beginning of one tradition: the proud creator Brahma, the fifth head, the skull that clung to Shiva's hand, and the wandering with that burden. Where the burden finally fell, and how Shiva became Kapaleeswarar, is in the full video linked with this Short.

மயிலாப்பூர் கபாலீஸ்வரர் கோயிலுக்குச் செல்பவர்கள், கோயில் குளத்தைச் சுற்றி நடப்பதையும், கருவறையின் அருகே மயில் வடிவில் அம்மை லிங்கத்தை வணங்கும் சிற்பத்தையும் காணலாம். ஒவ்வொரு ஆண்டும் பங்குனி மாதத்தில் அறுபத்துமூவர் திருவிழா மாடவீதிகளில் நடைபெறும். கோயில் நேரம் மற்றும் திருவிழா நாட்களை கோயில் அறிவிப்பில் சரிபார்த்துக்கொள்ளுங்கள்.

கதையின் சில பகுதிகள் மரபுவழிக் கதைகளை அடிப்படையாகக் கொண்டவை. அவை "மரபு" என்றே குறிப்பிடப்படுகின்றன. குரல், இசை, படங்கள் (தஞ்சாவூர் பாணி ஓவியங்கள்) AI மூலம் உருவாக்கப்பட்டவை.

இந்த Short பிடித்திருந்தால்:
1. Like செய்யுங்கள்
2. Ascension – The Sacred Journey சேனலை Subscribe செய்யுங்கள்
3. உங்கள் ஊர் கோயிலில் இதுபோன்ற ஒரு பெயர்க் கதை இருந்தால், Comment-ல் சொல்லுங்கள்

முழு வீடியோவைப் பார்க்க, இணைக்கப்பட்டுள்ள வீடியோவைத் தொடுங்கள்.

#Kapaleeswarar #Mylapore #KapaleeswararTemple #Brahma #Shiva #ChennaiTemples #TamilTemples #Shorts #AscensionTheSacredJourney"""
TAGS1 = open(EP + r"\short1_UPLOAD_PACK.txt", encoding="utf-8").read()
TAGS1 = TAGS1[TAGS1.index("TAGS (26"):].split("\n")[1].strip()
TAGS2 = ("tamil temple, temples, ascension the sacred journey, ascension tamil, kapaleeswarar temple, mylapore kapaleeswarar temple, "
         "why kapaleeswarar, kapaleeswarar meaning, kapalam skull shiva, brahma fifth head shiva, shiva bhikshatana, mylapore temple, "
         "chennai temples, tamilnadu temples, famous temples in tamilnadu, lord shiva temple tamil, shiva story tamil, temple mystery tamil, "
         "kovil varalaru, tamil spiritual, mylapore history, kapaleeswarar temple story, கபாலீஸ்வரர் கோயில், மயிலாப்பூர், tamil shorts, temple shorts")
P1 = "கலயம் வெடித்த அந்த நொடியில் என்ன நடந்திருக்கும் என்று நினைக்கிறீர்கள்? 🤔 உங்கள் யூகத்தை Comment-ல் எழுதுங்கள். உண்மை பதிலை இணைக்கப்பட்ட வீடியோவில் பாருங்கள்!"
P2 = "சிவபெருமான் கையிலிருந்த அந்த மண்டை ஓடு எங்கே விழுந்திருக்கும் என்று நினைக்கிறீர்கள்? 🤔 Comment-ல் எழுதுங்கள். பதில் இணைக்கப்பட்ட வீடியோவில்!"
T1 = ["ஒரு பாடல்... கலயம் வெடித்தது?! | The Pot of Ashes at Kapaleeswarar Temple, Mylapore #shorts",
      "10 பாடல்கள்... கலயத்தில் என்ன நடந்தது?! | Mylapore Temple Mystery #shorts",
      "மகளின் சாம்பல் கலயம்... ஏன் கரைக்கவில்லை?! | Kapaleeswarar Temple Story #shorts"]
T2 = ["கையில் மண்டை ஓடு?! | Why Is Shiva Called Kapaleeswarar? Mylapore Temple #shorts",
      "பிரம்மனின் ஐந்தாவது தலை... எங்கே விழுந்தது?! | Kapaleeswarar Temple Mylapore #shorts",
      "கபாலீஸ்வரர் பெயர் ஏன்? மண்டை ஓட்டின் ரகசியம்?! | Mylapore Shiva Temple #shorts"]
with open(EP + r"\UPLOAD_PACK_shorts.txt", "w", encoding="utf-8") as f:
    f.write("KAPALEESWARAR - 2 SHORTS - UPLOAD PACK\nBoth Shorts are cut from the long video's own ElevenLabs voice. Teasers: they ask the question and stop.\n"
            "Files: C:\\Users\\Radhika\\Kapaleeswarar_final\\shorts\\  (mp4 + .ta.srt + .en.srt + cover jpg)\n"
            "Upload by hand: tick 'altered/synthetic content', set 'Related video' = the long video (kapaleeswarar-poompavai), upload both .srt tracks.\n"
            "CTA = 'linked video' only (on-screen card at the end).\n\n")
    for num, (cover, hook, titles, desc, tags, pin) in enumerate([
            ("short1-cover.jpg", "கலயத்தில் என்ன?!", T1, d1, TAGS1, P1), ("short2-cover.jpg", "கையில் மண்டை ஓடு?!", T2, D2, TAGS2, P2)], 1):
        f.write("=" * 70 + f"\nSHORT {num}   file: kapaleeswarar-short-{num}.mp4   cover: {cover}   hook: {hook}\n" + "=" * 70 + "\nTITLES (pick one)\n")
        for i, t in enumerate(titles, 1):
            f.write(f"{i}. {t}   [{len(t)}]\n")
        f.write(f"RECOMMENDED: 1\n\nDESCRIPTION ({len(desc)} chars) - paste as is\n\n{desc}\n\nTAGS ({len(tags.split(', '))} tags, {len(tags)} chars)\n{tags}\n\nPINNED COMMENT\n{pin}\n\n")
print("pack written; descriptions:", len(d1), len(D2), "| tags:", len(TAGS1.split(', ')), len(TAGS2.split(', ')), "| title lens:", [len(t) for t in T1 + T2])
