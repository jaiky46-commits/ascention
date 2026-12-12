import re
D = "output/Ascention/chidambaram-rahasyam-2-short/"
desc = """சிதம்பரம் நடராஜர் கோயிலின் அந்தத் திரைக்கு இரண்டு நிறங்கள்… வெளியே கருப்பு, உள்ளே சிவப்பு! அது என்ன ரகசியம்? 😮 சிதம்பர ரகசியம் பாகம் 2 – ஒரு நிமிடத்தில்.
Chidambaram Secret Part 2: a curtain with two colours, a god worshipped in three forms, a viral magnetic-centre claim and a Nataraja statue in a Swiss science lab. So what is the secret? 🙏

சிதம்பரம் நடராஜர் கோயில் தமிழ்நாட்டின் கடலூர் மாவட்டத்தில் இருக்கிறது. தில்லை என்னும் மரக் காடாக இருந்த இந்த ஊரில், ஆடும் இறைவன் நடராஜராகக் கோயில் கொண்டிருக்கிறார். முதல் பாகத்தில், திரைக்குப் பின்னால் இருக்கும் வெறுமையைப் பார்த்தோம். இந்த இரண்டாம் பாகத்தில், அந்தத் திரையைச் சுற்றியுள்ள மேலும் சில புதிர்களைப் பார்க்கிறோம்.

இந்த Short-இல் நீங்கள் காண்பவை:
🔸 அந்தத் திரைக்கு இரண்டு நிறங்கள் உண்டு: வெளியே கருப்பு, உள்ளே சிவப்பு. இதற்குக் கோயில் மரபில் ஒரு பொருள் சொல்லப்படுகிறது.
🔸 இந்தக் கோயிலில் இறைவன் மூன்று நிலைகளில் வழிபடப்படுகிறார் என்கிறது கோயில் மரபு. மூன்றாவது நிலையில்… ஒன்றுமே இல்லை.
🔸 சமூக வலைதளங்களில் பரவும் ஒரு வைரல் செய்தி: நடராஜரின் கால் விரல் உலகின் காந்த மையத்தில் இருக்கிறதாம்! இது உண்மையா, வதந்தியா?
🔸 சுவிட்சர்லாந்தில் உள்ள ஒரு உலகப் புகழ்பெற்ற அறிவியல் ஆய்வகத்தில் ஒரு நடராஜர் சிலை நிற்கிறது. ஒரு கோயில் சிலைக்கு அங்கே என்ன வேலை?

இந்தப் புதிர்களுக்கான விடை, முழு வீடியோவில் இருக்கிறது. அந்த வீடியோவை இந்த Short-க்குக் கீழே லிங்க் செய்திருக்கிறோம். அந்த லிங்கைத் தொட்டு, இப்போதே பாருங்கள். ▶️

💬 உங்களுக்குத் தெரிந்த சிதம்பர ரகசியம் என்ன? கமெண்ட்டில் சொல்லுங்கள்!

Chidambaram, also called Thillai, is one of the most important Shiva temples in Tamil Nadu and the Pancha Bhoota temple of Space (Akasha). The shrine's famous Chidambara Rahasyam is the empty space behind a curtain, hung with golden garlands. In this Part 2 we raise more questions: why is the curtain black outside and red inside, what are the three forms in which God is worshipped here, is the claim about Nataraja's toe and the magnetic centre of the earth true, and why does a Nataraja statue stand in a science laboratory in Switzerland?

Traditions and legends are labelled as temple tradition (கோயில் மரபு), and the viral claim is labelled as a viral claim. Nothing here is presented as scientific fact.

⏱️ இந்த Short ஒரு டீசர். முழு விளக்கம் முழு வீடியோவில்.

இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய…

எங்கள் சேனலை Subscribe செய்யுங்கள்!

ஒவ்வொரு கோயிலும் ஒரு கதை.

💬 Subtitles: Tamil, English.
ℹ️ AI குரல் (Microsoft neural TTS). Images: AI-generated art (Google Flow), illustrative only.

#Shorts #சிதம்பரம் #Chidambaram #Nataraja #நடராஜர் #சிதம்பரரகசியம் #ChidambaraRahasyam #Thillai #PanchaBhoota #Shiva #சிவன் #TamilTemples #TempleSecrets #TempleHistory #Aanmeegam #OmNamahShivaya #Ascension"""
tags = ["tamil temple","temples","ascension","சிதம்பரம்","சிதம்பர ரகசியம்","தில்லை நடராஜர்","நடராஜர்","பொன்னம்பலம்","பஞ்ச பூத ஸ்தலம்","சிவன் கோயில்","கோயில் ரகசியம்","Chidambaram","Chidambaram temple","Chidambara Rahasyam","Chidambaram secret","Thillai Nataraja","Nataraja temple","Nataraja statue CERN","Pancha Bhoota","Shiva temple","Tamil temples","Temple secrets","Tamil Nadu temples","Ascension The Sacred Journey","Shorts","Tamil shorts"]
titles = ["அது என்ன ரகசியம்?! 😮 சிதம்பரம் பாகம் 2 | Chidambaram Secret Part 2 #Shorts",
 "கருப்பு வெளியே, சிவப்பு உள்ளே! சிதம்பரத் திரையின் ரகசியம் | Chidambaram Curtain #Shorts",
 "நடராஜர் கால் விரல் காந்த மையத்தில்? 😮 உண்மையா? | Chidambaram Myth #Shorts"]
for t in titles: assert len(t) <= 100, len(t)
print("desc chars", len(desc), "tags", len(tags), "tag chars", len(", ".join(tags)))
assert 2400 <= len(desc) <= 3000 and 25 <= len(tags) <= 27
pin = "சிதம்பரத் திரை கருப்பு வெளியே, சிவப்பு உள்ளே… இதன் பொருள் என்னவாக இருக்கும்? உங்கள் யூகத்தைக் கமெண்ட்டில் சொல்லுங்கள் 👇 விடை முழு வீடியோவில்: (long-video link)"
out = f"""TITLE (pick one; #1 recommended):
1. {titles[0]}
2. {titles[1]}
3. {titles[2]}

DESCRIPTION ({len(desc)} chars):
{desc}

TAGS ({len(tags)} tags, {len(', '.join(tags))} chars):
{', '.join(tags)}

PINNED COMMENT (post it yourself, then Pin):
{pin}

COVER TEXT: அது என்ன ரகசியம்?!  (badge: சிதம்பரம் · பாகம் 2)

LINK IT: YouTube Studio -> Content -> Shorts -> this Short -> Details -> "Related video" -> the Chidambaram long video -> Save.
Post as Part 2 after Part 1 (chidambaram-rahasyam-short). Add both to the playlists: Pancha Bhoota, Monday Shiva Secrets, 1-Minute Temple Secrets.

UPLOAD SETTINGS:
- Video: chidambaram-rahasyam-2-short.mp4 (vertical) | Cover: chidambaram-rahasyam-2-short.thumb.jpg
- Subtitles: chidambaram-rahasyam-2-short.ta.srt (Tamil) and chidambaram-rahasyam-2-short.en.srt (English)
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES (AI voice + AI art)
- Upload by hand in YouTube Studio.
"""
import os; os.makedirs(D, exist_ok=True)
open(D + "UPLOAD_PACK.txt", "w", encoding="utf-8").write(out)
open(D + "youtube_upload.txt", "w", encoding="utf-8").write(out)
