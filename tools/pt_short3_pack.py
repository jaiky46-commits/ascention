r"""Writes UPLOAD_PACK.txt for the two Parthasarathy Part 1 Shorts (teasers). usage: pt_short_pack.py"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
OUTRO = "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை."
BASE_TAGS = ["tamil temple", "temples", "ascension the sacred journey", "ascension tamil", "parthasarathy temple", "parthasarathy perumal",
             "triplicane temple", "thiruvallikeni", "perumal temple tamil", "lord vishnu temple tamil", "108 divya desam", "chennai temples",
             "tamilnadu temples", "famous temples in tamilnadu", "temple stories tamil", "kovil varalaru", "tamil shorts", "shorts"]

P = {"3": dict(
 titles=["பார்த்தசாரதி... ஏன் இந்தப் பெயர்?! ஆயுதம் ஏந்தாத தேரோட்டி | Why Parthasarathy? #Shorts",
         "அர்ஜுனன் கண்ணனை மட்டுமே கேட்டது ஏன்? பார்த்தசாரதி பெயர்க் கதை | Parthasarathy Name Story #Shorts",
         "உலகைக் காக்கும் இறைவன் தேரோட்டி ஆனது ஏன்? | Triplicane Parthasarathy Temple #Shorts"],
 cover="cover_short3_1080x1920.jpg",
 hook="பார்த்தசாரதி... ஏன் இந்தப் பெயர்?!",
 d1="பார்த்தன் என்றால் அர்ஜுனன், சாரதி என்றால் தேரோட்டி. உலகைக் காக்கும் இறைவன் ஒரு மனிதனின் தேரோட்டி ஆனது ஏன்? இதுதான் அந்தப் பெயருக்குப் பின்னால் உள்ள கதை.",
 body=["இந்தக் குறும்படத்தில் நீங்கள் காண்பவை: பார்த்தசாரதி என்ற பெயரின் அர்த்தம்; குருக்ஷேத்திரப் போருக்கு முன்பு துரியோதனனும் அர்ஜுனனும் ஒரே நேரத்தில் கண்ணனிடம் உதவி கேட்டு வந்த காட்சி; கண்ணன் முன்வைத்த இரண்டு தேர்வுகள்; துரியோதனன் செய்த தேர்வும் அர்ஜுனன் செய்த தேர்வும்; அந்தத் தேர்வு கொடுத்த பெயர்.",
       "கதை அங்கே முடியவில்லை. எதிரே நின்றவர் பீஷ்மர்; அவரும் ஒரு சபதம் எடுத்தார். போர்க்களத்தில் அர்ஜுனன் வில்லைக் கீழே போட்டபோது, இறைவன் ஒரு வார்த்தை சொன்னார். இன்றும் திருவல்லிக்கேணி உற்சவரின் முகத்தில் சின்னச் சின்னத் தழும்புகள் உள்ளன; பெருமாளுக்கு மீசை உண்டு; கையில் சக்கரம் இல்லை. ஏன்? இந்த ரகசியங்களுக்கெல்லாம் முழு விடை நீண்ட வீடியோவில் இருக்கிறது."],
 cues=["பார்த்தசாரதி, பெயரின் அர்த்தம்", "பார்த்தன், சாரதி", "தேரோட்டி ஆனது ஏன்?", "கண்ணனிடம் இருவர்", "கண்ணன் முன்வைத்த தேர்வு", "படையா, கண்ணனா?", "பார்த்தசாரதி என்ற பெயர்", "பீஷ்மரின் சபதம்", "வில்லைக் கீழே போட்ட அர்ஜுனன்", "உற்சவர் முகத்தில் தழும்புகள்", "முழு விடை நீண்ட வீடியோவில்", "சப்ஸ்கிரைப் செய்யுங்கள்"],
 bullets=["பார்த்தன் என்றால் அர்ஜுனன், சாரதி என்றால் தேரோட்டி", "படையா, ஆயுதம் ஏந்தாத கண்ணனா என்ற தேர்வு", "அந்தத் தேர்வு கொடுத்த பெயர்"],
 comment_q="இன்றைய கேள்வி: படையா, ஆயுதமே ஏந்தாத கண்ணன் மட்டுமா? நீங்கள் அந்த இடத்தில் இருந்தால் எதைக் கேட்டிருப்பீர்கள்? கீழே எழுதுங்கள் 👇",
 en="Partha means Arjuna, Sarathi means charioteer. Duryodhana took Krishna's army, but Arjuna asked for Krishna alone, with no weapon, and that choice gave the name. This Short tells the story behind the name; the secrets at the end are answered in the linked long video (Parthasarathy Temple, Thiruvallikeni, Chennai, Part 1). Tamil with English subtitles: turn on CC.",
 extra_tags=["parthasarathy meaning", "partha sarathi name", "arjuna charioteer", "krishna charioteer", "kurukshetra story", "bhishma vow", "krishna arjuna choice", "mahabharata tamil", "why parthasarathy"],
 tail="",
 hashtags="#ParthasarathyTemple #Thiruvallikeni #Triplicane #Parthasarathy #Krishna #Arjuna #Mahabharatham #108DivyaDesam #TamilShorts #Ascension"),
}


def build(sid):
    p = P[sid]
    D = f"output/Ascention/parthasarathy-part1-short-{sid}"
    L = json.load(open(f"{D}/voice/timing_ledger.json", encoding="utf-8"))["cues"]
    def ts(t):
        return f"{int(t // 60):02d}:{int(t % 60):02d}"
    chap = "\n".join(f"{ts(c['start_s'])} {n}" for c, n in zip(L, p["cues"]))
    desc = f"""{p['d1']}
Parthasarathy Temple, Triplicane (Thiruvallikeni), Chennai: the story behind the name, a Short. The full answer is in the linked long video.

""" + "\n\n".join(p["body"]) + f"""

⏱ இந்த வீடியோவில்:
{chap}

🔥 இந்தக் குறும்படத்தில் என்ன இருக்கிறது?
""" + "\n".join("• " + b for b in p["bullets"]) + f"""

▶️ முழு வீடியோ (கீழே உள்ள இணைப்பு): {{LONG_LINK}}

💬 உங்கள் கருத்து: {p['comment_q'].split(': ', 1)[1].replace(' 👇', '')}

📌 இந்தக் குறும்படம் பெயருக்குப் பின்னால் உள்ள கதை. வீடியோவின் முடிவில் சொல்வது போல, முழு விடைக்கு நீண்ட வீடியோவைப் பாருங்கள்; எங்கள் சேனலைச் சப்ஸ்கிரைப் செய்யுங்கள்.

📖 நம்பிக்கை எது, ஆதாரம் எது?
இங்கே சொல்லப்படுபவை கோயில் மரபு மற்றும் தலபுராணமாகச் சொல்லப்படும் கதைகள்; அவை மரபாகவே சொல்லப்படுகின்றன. காட்சிகள் அனைத்தும் கலைஞரின் கற்பனை (AI உதவியுடன் உருவாக்கப்பட்ட ஓவியக் காட்சிகள்), உண்மையான புகைப்படங்கள் அல்ல; குரலும் AI மூலம் உருவாக்கப்பட்டது.

{OUTRO}

🌐 English: {p['en']}

Keywords: parthasarathy temple, triplicane temple, thiruvallikeni,{{KW108}} chennai temples, perumal temple tamil, tamil shorts

{p['hashtags']}"""
    desc = desc.replace("{KW108}", " 108 divya desam,")
    base = list(BASE_TAGS)
    tags = base[:-1] + p["extra_tags"][: 27 - len(BASE_TAGS)] + ["shorts"]
    tags = tags[:27]
    assert 25 <= len(tags) <= 27, len(tags)
    n = len(desc)
    # YouTube counts the placeholder as the real link (~43 chars); keep the length inside 2,400-3,000 either way
    n_real = n + 2 * (43 - len("{LONG_LINK}"))
    print("LEN", n); assert 2400 <= n <= 3000 and 2400 <= n_real <= 3000, (sid, n, n_real)
    tag_chars = sum(len(t) for t in tags) + 2 * len(tags)
    txt = f"""UPLOAD PACK, parthasarathy-part1-short-{sid}  (Ascension - The Sacred Journey; Tamil Short, story Short, companion to the Part 1 long video)
============================================================
FILES (this folder)
  Video     : parthasarathy-part1-short-{sid}.mp4   (1080x1920, burned Tamil captions; NO sound effects, voice + light music bed only)
  Subtitles : parthasarathy-part1-short-{sid}.ta.srt  and  parthasarathy-part1-short-{sid}.en.srt  (upload BOTH)
  Cover     : {p['cover']}  (in this folder)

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
  - Never answers: no reason for the moustache / scars / missing discus, and no five-Perumal reveal (these are only raised as questions at the end).
  - End of the Short (spoken + end card): "watch the linked long video" + "subscribe". Description says the same. No other video is linked.
  - Every claim in title, description and tags is in the Short's own spoken text (SHORT3.md cues) or is the plain identity of the temple (Parthasarathy, Thiruvallikeni) already used by the cover.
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


build("3")
