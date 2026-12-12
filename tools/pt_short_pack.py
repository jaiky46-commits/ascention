r"""Writes UPLOAD_PACK.txt for the two Parthasarathy Part 1 Shorts (teasers). usage: pt_short_pack.py"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
OUTRO = "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை."
BASE_TAGS = ["tamil temple", "temples", "ascension the sacred journey", "ascension tamil", "parthasarathy temple", "parthasarathy perumal",
             "triplicane temple", "thiruvallikeni", "perumal temple tamil", "lord vishnu temple tamil", "108 divya desam", "chennai temples",
             "tamilnadu temples", "famous temples in tamilnadu", "temple stories tamil", "kovil varalaru", "tamil shorts", "shorts"]

P = {
"1": dict(
 titles=["மீசை வைத்த பெருமாள்?! 108 திவ்ய தேசத்தில் ஒரே கோயில் | Parthasarathy Temple #Shorts",
         "பெருமாளுக்கு மீசையா? கையில் சக்கரம் இல்லாத இறைவன் | Perumal with Moustache #Shorts",
         "ஒரே கோயிலில் ஐந்து பெருமாள்?! திருவல்லிக்கேணி மர்மம் | Triplicane Temple #Shorts"],
 cover="cover_short1_1080x1920.jpg",
 hook="மீசை வைத்த பெருமாள்?!",
 d1="நூற்று எட்டு திவ்ய தேசங்கள், நூற்று எட்டு பெருமாள்கள். ஆனால் ஒரே ஒரு கோயிலில் மட்டும், பெருமாளுக்கு மீசை இருக்கிறது! கையில் சக்கரம் இல்லை, சங்கு மட்டும். ஏன்? திருவல்லிக்கேணி பார்த்தசாரதி கோயில் புதிர்.",
 body=["இந்தக் குறும்படத்தில் நீங்கள் காண்பவை: நூற்று எட்டு திவ்ய தேசங்களில் ஒரே ஒரு கோயிலில் மட்டும் மீசையுடன் காட்சி தரும் பெருமாள்; கையில் சக்கரம் இல்லாமல், சங்கை மட்டும் ஏந்தி, இன்னொரு கையால் தன் பாதத்தைச் சுட்டிக் காட்டும் திருக்கோலம்; அந்த இடம் ஒரு காலத்தில் துளசிக் காடாகவும், நடுவே அல்லிக் குளத்துடனும் இருந்தது என்ற கதை; இறைவனை ஒரே ஒரு கோலத்தில் காண ஆசைப்பட்டு ஒரு மன்னன் செய்த தவம்; இன்னொரு மர்மமாக, இந்தக் கோயிலுக்குள் ஒரே இடத்தில் ஐந்து பெருமாள்கள்.",
       "இறைவனுக்கு ஏன் மீசை? ஏன் ஆயுதம் இல்லை? அவர் யாருக்காக முன்னால் நின்றார்? இந்தக் குறும்படம் கேள்விகளை மட்டுமே எழுப்புகிறது; விடையை நாங்கள் இங்கே சொல்லவில்லை. அந்த விடை முழு வீடியோவில் இருக்கிறது."],
 cues=["நூற்று எட்டு திவ்ய தேசங்கள்", "மீசை வைத்த பெருமாள்", "சங்கு மட்டும், சக்கரம் இல்லை", "துளசிக் காடு, அல்லிக் குளம்", "மன்னனின் தவம்", "ஒரே இடத்தில் ஐந்து பெருமாள்கள்", "மீசை ஏன்? ஆயுதம் ஏன் இல்லை?", "விடை, முழு வீடியோவில்"],
 bullets=["நூற்று எட்டு திவ்ய தேசங்கள், ஆனால் ஒரே கோயிலில் மீசையுள்ள பெருமாள்", "கையில் சக்கரம் இல்லை, சங்கு மட்டும்", "இன்னொரு கை, கீழே தன் பாதத்தைச் சுட்டுகிறது", "துளசிக் காடும் அல்லிக் குளமும்", "ஒரே கோலத்தில் இறைவனைக் காண ஆசைப்பட்ட மன்னனின் தவம்", "ஒரே இடத்தில் ஐந்து பெருமாள்கள் என்ற மர்மம்"],
 comment_q="இன்றைய கேள்வி: நூற்று எட்டு திவ்ய தேசங்களில் ஒரே ஒரு பெருமாளுக்கு மட்டும் மீசை. ஏன் என்று நீங்கள் நினைக்கிறீர்கள்? உங்கள் யூகத்தை எழுதுங்கள் 👇",
 en="Of the 108 Divya Desams, in just one temple the Perumal wears a moustache. He holds only the conch, no discus. Why the moustache? Why no weapon? For whom did he stand in front? This Short only asks; the answer is in the linked full video (Parthasarathy Temple, Thiruvallikeni, Chennai, Part 1). Tamil with English subtitles: turn on CC.",
 extra_tags=["perumal with moustache", "mustache perumal", "five perumal", "tulasi forest", "lily pond", "perumal no chakra", "conch perumal"],
 tail="இது குறும்படம் மட்டுமே; முழுக் கதை, பகுதி 1: {LONG_LINK}",
 hashtags="#ParthasarathyTemple #Thiruvallikeni #Triplicane #Perumal #108DivyaDesam #TamilShorts #ChennaiTemples #Ascension #TempleMystery"),
"2": dict(
 titles=["முகத்தில் யாருடைய அம்பு?! திருவல்லிக்கேணி பெருமாள் தழும்பு | Triplicane Temple #Shorts",
         "ஆயுதம் தொடாத தேரோட்டி! பெருமாள் முகத்தில் தழும்புகள் | Parthasarathy Scars #Shorts",
         "திருவல்லிக்கேணி உற்சவர் முகத்தில் தழும்பு ஏன்? | Parthasarathy Perumal Mystery #Shorts"],
 cover="cover_short2_1080x1920.jpg",
 hook="முகத்தில் யாருடைய அம்பு?!",
 d1="ஒரு பெரும் போர். தேரோட்டி ஒரு சபதம் செய்தார்: நான் ஆயுதம் தொட மாட்டேன். எதிரே, யாராலும் வெல்ல முடியாத வீரர். பிறகு அம்புகள் மழை போலப் பாய்ந்தன. இன்றும் சென்னை திருவல்லிக்கேணிக் கோயில் உற்சவர் முகத்தில் தழும்புகள். யாருடைய அம்புகள்?",
 body=["இந்தக் குறும்படத்தில் நீங்கள் காண்பவை: இரண்டு பக்கமும் கடல் போன்ற படைகள் நிற்கும் ஒரு பெரும் போர்; போருக்கு முன் தேரோட்டி செய்த சபதம், நான் ஆயுதம் தொட மாட்டேன்; எதிரே யாராலும் வெல்ல முடியாத ஒரு வீரரும் எடுத்த சபதம்; மழை போலப் பாய்ந்த அம்புகள்; உடைந்து அமர்ந்த ஒரு பக்தனுக்கு முன்னால் அசையாமல் நின்ற இறைவன்.",
       "இன்றும், சென்னை திருவல்லிக்கேணிக் கோயிலின் உற்சவர் முகத்தில் சின்னச் சின்னத் தழும்புகள் உள்ளன. திருமஞ்சனத்தில் அந்தத் திருமேனி பொன்னிறமாகத் தோன்றும் என்கிறார்கள் அர்ச்சகர்கள். அந்தத் தழும்புகள் யாருடைய அம்புகளின் அடையாளம்? இறைவன் ஏன் அதைத் தாங்கினார்? இந்தக் குறும்படம் கேள்வியை மட்டுமே எழுப்புகிறது; விடையை இங்கே சொல்லவில்லை. அது முழு வீடியோவில் இருக்கிறது."],
 cues=["ஒரு பெரும் போர்", "தேரோட்டியின் சபதம்", "வெல்ல முடியாத வீரர்", "அம்பு மழை", "உடைந்த பக்தன், அசையாத இறைவன்", "உற்சவர் முகத்தில் தழும்புகள்", "திருமஞ்சனம், பொன்னிறம்", "யாருடைய அம்பு?"],
 bullets=["ஆயுதம் தொட மாட்டேன் என்ற தேரோட்டியின் சபதம்", "வெல்ல முடியாத வீரரின் சபதம்", "மழை போலப் பாய்ந்த அம்புகள்", "திருவல்லிக்கேணி உற்சவர் முகத்தில் தழும்புகள்", "திருமஞ்சனத்தில் பொன்னிறமாகத் தோன்றும் திருமேனி (அர்ச்சகர்கள் சொல்வது)"],
 comment_q="இன்றைய கேள்வி: திருவல்லிக்கேணி உற்சவர் முகத்தில் உள்ள தழும்புகள் யாருடைய அம்புகளின் அடையாளம் என்று நினைக்கிறீர்கள்? இறைவன் ஏன் அதைத் தாங்கினார்? உங்கள் யூகத்தை எழுதுங்கள் 👇",
 en="Before a great war, the charioteer vowed not to touch a weapon. Then arrows flew like rain. Even today the utsava idol at the Thiruvallikeni temple in Chennai has tiny scars on its face. Whose arrows left them? This Short only asks; the answer is in the linked full video (Parthasarathy Temple, Part 1). Tamil with English subtitles: turn on CC.",
 extra_tags=["parthasarathy scars", "perumal face scars", "utsavar scars", "charioteer vow", "arrow scars", "thirumanjanam", "perumal temple scars", "tamil temple mystery"],
 tail="இது குறும்படம் மட்டுமே; முழுக் கதை, பகுதி 1: {LONG_LINK}",
 hashtags="#ParthasarathyTemple #Thiruvallikeni #Triplicane #Perumal #TamilShorts #ChennaiTemples #Ascension #TempleMystery"),
}


def build(sid):
    p = P[sid]
    D = f"output/Ascention/parthasarathy-part1-short-{sid}"
    L = json.load(open(f"{D}/voice/timing_ledger.json", encoding="utf-8"))["cues"]
    def ts(t):
        return f"{int(t // 60):02d}:{int(t % 60):02d}"
    chap = "\n".join(f"{ts(c['start_s'])} {n}" for c, n in zip(L, p["cues"]))
    desc = f"""{p['d1']}
Parthasarathy Temple, Triplicane (Thiruvallikeni), Chennai: a teaser Short. The answer is in the linked video.

""" + "\n\n".join(p["body"]) + f"""

⏱ இந்த வீடியோவில்:
{chap}

🔥 இந்தக் குறும்படத்தில் என்ன இருக்கிறது?
""" + "\n".join("• " + b for b in p["bullets"]) + f"""

▶️ முழு வீடியோ (கீழே உள்ள இணைப்பு): {{LONG_LINK}}

💬 உங்கள் கருத்து: {p['comment_q'].split(': ', 1)[1].replace(' உங்கள் யூகத்தை எழுதுங்கள் 👇', '')} உங்கள் யூகத்தை, கீழே கமெண்டில் சொல்லுங்கள்.

📖 நம்பிக்கை எது, ஆதாரம் எது?
இங்கே சொல்லப்படுபவை கோயில் மரபு மற்றும் தலபுராணமாகச் சொல்லப்படும் கதைகள்; அவை மரபாகவே சொல்லப்படுகின்றன. காட்சிகள் அனைத்தும் கலைஞரின் கற்பனை (AI உதவியுடன் உருவாக்கப்பட்ட ஓவியக் காட்சிகள்), உண்மையான புகைப்படங்கள் அல்ல; குரலும் AI மூலம் உருவாக்கப்பட்டது.

{OUTRO}

🔔 சப்ஸ்கிரைப் செய்து, பெல் ஐகானை அழுத்தினால், அடுத்த கதை வந்தவுடன் உங்களுக்குத் தெரியும்.

🌐 English: {p['en']}

Keywords: parthasarathy temple, triplicane temple, thiruvallikeni,{{KW108}} chennai temples, perumal temple tamil, tamil shorts

{p['hashtags']}"""
    desc = desc.replace("{KW108}", " 108 divya desam," if sid == "1" else "")
    base = [t for t in BASE_TAGS if not (sid == "2" and t == "108 divya desam")]
    tags = base[:-1] + p["extra_tags"][: 27 - len(BASE_TAGS) + 1 - 0] + ["shorts"]
    tags = tags[:27]
    assert 25 <= len(tags) <= 27, len(tags)
    n = len(desc)
    # YouTube counts the placeholder as the real link (~43 chars); keep the length inside 2,400-3,000 either way
    n_real = n + 2 * (43 - len("{LONG_LINK}"))
    print("LEN", n); assert 2400 <= n <= 3000 and 2400 <= n_real <= 3000, (sid, n, n_real)
    tag_chars = sum(len(t) for t in tags) + 2 * len(tags)
    txt = f"""UPLOAD PACK, parthasarathy-part1-short-{sid}  (Ascension - The Sacred Journey; Tamil Short, teaser of the Part 1 long video)
============================================================
FILES (this folder)
  Video     : parthasarathy-part1-short-{sid}.mp4   (1080x1920, burned Tamil captions; SFX + music bed)
  Backup    : parthasarathy-part1-short-{sid}_nosfx.mp4 (no sound effects, only if wanted)
  Subtitles : parthasarathy-part1-short-{sid}.ta.srt  and  parthasarathy-part1-short-{sid}.en.srt  (upload BOTH)
  Cover     : ..\\parthasarathy-part1\\{p['cover']}  (made by the cover agent; not built here)

TITLES (100 characters or fewer; #1 matches the cover hook "{p['hook']}")
""" + "\n".join(f"  {i}. {t}   [{len(t)}]" for i, t in enumerate(p["titles"], 1)) + f"""
  Alternates #2 / #3 are for a title test. Shorts title differs from the long video's title on purpose.

DESCRIPTION ({n} characters)
------------------------------------------------------------
{desc}
------------------------------------------------------------

TAGS ({len(tags)} tags, {tag_chars} characters)
{", ".join(tags)}

PINNED COMMENT (post, then Pin)
{p['comment_q']}
▶️ முழு வீடியோ: {{LONG_LINK}}

TEASER CHECK
  - Never answers: no reason for the moustache / no reason for no weapon / no name of the archer / no reveal of the five Perumals or the scars' cause.
  - CTA wording = "linked video" only (spoken + description). No other video is linked.
  - Every claim in title, description and tags is in the Short's own spoken text (SHORTS.md cues) or is the plain identity of the temple (Parthasarathy, Thiruvallikeni) already used by the cover.
  - Honest labels: pictures are artist's imagination (AI), voice is AI; both stated in the description.

UPLOAD CHECKLIST (manual in YouTube Studio)
  [ ] Replace {{LONG_LINK}} (description + pinned comment) with the Part 1 long video URL after it is uploaded.
  [ ] Tick "Altered or synthetic content" (AI voice + AI visuals).
  [ ] Language: Tamil (title/description and audio). Upload .ta.srt (Tamil) and .en.srt (English) as subtitles.
  [ ] Shorts have no custom thumbnail in the app: the cover is the feed image / first-frame reference; use the file above where Studio allows it.
  [ ] Post the pinned comment, pin it.
  [ ] Before upload, ask a native Tamil speaker to check the wording.
"""
    open(f"{D}/UPLOAD_PACK.txt", "w", encoding="utf-8").write(txt)
    print(sid, "desc", n, n_real, "tags", len(tags), "titles", [len(t) for t in p["titles"]])


for s in ("1", "2"):
    build(s)
