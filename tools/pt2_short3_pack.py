r"""UPLOAD_PACK.txt for Parthasarathy Part 2 Short 3 (Madhuman / four brothers)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
SLUG = "parthasarathy-part2-short-3"; D = f"output/Ascention/{SLUG}"
OUTRO = "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை."
titles = ["ராமனுடன் ஏன் மூன்று சகோதரர்கள்?! மதுமான் முனிவரின் கதை | Parthasarathy Temple #Shorts",
          "பரதன் கையில் சாமரம், சத்ருக்னன் கையில் குடை! திருவல்லிக்கேணி ராமர் | Triplicane #Shorts",
          "நான்கு சகோதரர்களும் ஒன்றாக! திருவல்லிக்கேணி கோதண்டராமர் | Madhuman Story #Shorts"]
cues = ["ராமர் கோயிலில் யார் இருப்பார்கள்?", "பரதனும் சத்ருக்னனும் கூட! ஏன்?", "மதுமான் முனிவர், ராமாயணம்", "சகோதரர்கள் பிரிந்த காலங்கள்", "முனிவரின் வேண்டுதல்", "கோதண்டராமர், குடும்பத்துடன்", "சாமரம், வெண் குடை, சேவை", "அனுமன், பணிவு", "மணிகள், பறக்கத் தயாரான பெருமாள்: இரண்டு புதிர்கள்", "ஐந்து பெருமாள்கள், ஒரு ரகசிய இழை", "முழு விடை: நீண்ட வீடியோவில்", "சப்ஸ்கிரைப் செய்யுங்கள்"]
L = json.load(open(f"{D}/voice/timing_ledger.json", encoding="utf-8"))["cues"]
ts = lambda t: f"{int(t // 60):02d}:{int(t % 60):02d}"
chap = "\n".join(f"{ts(c['start_s'])} {n}" for c, n in zip(L, cues))
en = ("In the Thiruvallikeni temple in Chennai, Bharata and Shatrughna stand beside Rama, Sita, Lakshmana and Hanuman: all four brothers together. Why? The story of Sage Madhuman, who prayed to see the Lord with all his brothers happy around him. Lakshmana holds a bow, Bharata a chamara, Shatrughna a white umbrella: they serve Rama. Full story in the linked long video (Part 2). Tamil with English subtitles: turn on CC.")
desc = f"""பொதுவாக ராமர் கோயிலில் யார் இருப்பார்கள்? ராமன், சீதை, லட்சுமணன், அனுமன். ஆனால் சென்னை, திருவல்லிக்கேணிக் கோயிலில், பரதனும் சத்ருக்னனும் கூட நிற்கிறார்கள்! நான்கு சகோதரர்களும் ஒன்றாக! ஏன்? இது மதுமான் முனிவரின் கதை.

இது திருவல்லிக்கேணி பார்த்தசாரதி கோயிலைப் பற்றிய நீண்ட வீடியோவில் (பகுதி 2) சொல்லப்படும் மதுமான் / நான்கு சகோதரர்கள் கதையின் குறும்பதிப்பு. முழு வீடியோவுக்கான இணைப்பு கீழே உள்ளது.

இந்தக் குறும்படத்தில்: ராமாயணத்தை உருகி உருகிப் படித்த மதுமான் முனிவர்; சகோதரர்கள் பிரிந்த பதினான்கு ஆண்டு வனவாசமும் அரசாட்சியின் பாரமும் அவர் மனதை உடைத்தது; இந்தக் காட்டில் தவம் இருந்து, சகோதரர்கள் அனைவரும் இறைவனைச் சுற்றி மகிழ்ச்சியாக இருக்கும் கோலத்தைக் காண வேண்டினார்; கோதண்டராமனாக இறைவன் குடும்பத்துடன் தோன்றினார்; லட்சுமணன் கையில் வில், பரதன் கையில் சாமரம், சத்ருக்னன் கையில் வெண் குடை.

⏱ இந்த வீடியோவில்:
{chap}

இது ஒரே ஒரு சந்நிதியின் கதை. இதே கோயிலில், இன்னொரு சந்நிதியில் மணிகளுக்கு நாக்கே இல்லை; வேறொரு சந்நிதியில் ஒரு பெருமாள் அடுத்த நொடியே பறக்கத் தயாராக இருக்கிறார்; ஒரே கோயிலில் ஐந்து பெருமாள்கள், அவர்களை இணைக்கும் ஒரு ரகசிய இழை இருக்கிறது. அவை என்ன என்பதை இங்கே சொல்லவில்லை. முழு விடை நீண்ட வீடியோவில் இருக்கிறது.

▶️ முழு வீடியோ (கீழே உள்ள இணைப்பு): {{LONG_LINK}}
நீண்ட வீடியோவைக் கட்டாயம் பாருங்கள், பிறகு சேனலை சப்ஸ்கிரைப் செய்யுங்கள்.

💬 உங்கள் கருத்து: ராமனுடன் நான்கு சகோதரர்களும் ஒரே சந்நிதியில் இருப்பதைப் பற்றி என்ன நினைக்கிறீர்கள்? கீழே கமெண்டில் சொல்லுங்கள்.

📖 நம்பிக்கை எது, ஆதாரம் எது?
இங்கே சொல்லப்படுபவை கோயில் மரபு மற்றும் தலபுராணமாகச் சொல்லப்படும் கதைகள்; அவை மரபாகவே சொல்லப்படுகின்றன. காட்சிகள் அனைத்தும் கலைஞரின் கற்பனை (AI உதவியுடன் உருவாக்கப்பட்ட ஓவியக் காட்சிகள்), உண்மையான புகைப்படங்கள் அல்ல; குரலும் AI மூலம் உருவாக்கப்பட்டது. 

{OUTRO}

🌐 English: {en}

#ParthasarathyTemple #Thiruvallikeni #Triplicane #Rama #Madhuman #Perumal #TamilShorts #ChennaiTemples #Ascension"""
tags = ["tamil temple", "temples", "ascension the sacred journey", "ascension tamil", "parthasarathy temple", "parthasarathy perumal", "triplicane temple", "thiruvallikeni",
        "perumal temple tamil", "lord vishnu temple tamil", "108 divya desam", "chennai temples", "tamilnadu temples", "famous temples in tamilnadu", "temple stories tamil",
        "kovil varalaru", "madhuman sage", "four brothers rama", "rama bharata shatrughna", "kodandarama", "rama temple chennai", "ramayana story tamil", "hanuman temple story",
        "temple mystery tamil", "tamil shorts", "shorts"]
n = len(desc); nreal = n + 2 * (43 - len("{LONG_LINK}"))
print("desc", n, nreal, "tags", len(tags), [len(t) for t in titles])
assert 2400 <= n <= 3000 and 2400 <= nreal <= 3000 and 25 <= len(tags) <= 27 and all(len(t) <= 100 for t in titles)
q = "இன்றைய கேள்வி: ராமனுடன் பரதனும் சத்ருக்னனும் ஒரே சந்நிதியில் நிற்பது ஏன் என்று நீங்கள் நினைக்கிறீர்கள்? உங்கள் யூகத்தை எழுதுங்கள் 👇"
txt = f"""UPLOAD PACK, {SLUG}  (Ascension - The Sacred Journey; Tamil Short from the Part 2 long video)
============================================================
FILES (this folder)
  Video     : {SLUG}.mp4   (1080x1920, burned Tamil captions; voice + light music bed ONLY, NO sound effects)
  Subtitles : {SLUG}.ta.srt  and  {SLUG}.en.srt  (upload BOTH)
  Cover     : cover_short3_1080x1920.jpg

TITLES (100 characters or fewer; #1 matches the cover hook "ராமனுடன் ஏன் மூன்று சகோதரர்கள்?!")
""" + "\n".join(f"  {i}. {t}   [{len(t)}]" for i, t in enumerate(titles, 1)) + f"""

DESCRIPTION ({n} characters)
------------------------------------------------------------
{desc}
------------------------------------------------------------

TAGS ({len(tags)} tags)
{", ".join(tags)}

PINNED COMMENT (post, then Pin)
{q}
▶️ முழு வீடியோ: {{LONG_LINK}}

TEASER CHECK
  - Tells the Madhuman / four-brothers story (long video, Part 2). Does NOT answer: why the bells are silent, why one Perumal is ready to fly, what the secret thread joining the five Perumals is.
  - CTA wording = "linked long video" + subscribe (spoken, on the end card, and in the description).
  - Every claim is in the Short's own spoken text (SHORT3.md) / Part 2 narration. Pictures = artist's imagination (AI); voice = AI; both stated.

UPLOAD CHECKLIST (manual in YouTube Studio)
  [ ] Replace {{LONG_LINK}} (description + pinned comment) with the Part 2 long video URL.
  [ ] Tick "Altered or synthetic content" (AI voice + AI visuals).
  [ ] Language: Tamil. Upload .ta.srt and .en.srt as subtitles.
  [ ] Post the pinned comment, pin it.
  [ ] Before upload, ask a native Tamil speaker to check the wording.
"""
open(f"{D}/UPLOAD_PACK.txt", "w", encoding="utf-8").write(txt)
