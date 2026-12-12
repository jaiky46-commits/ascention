r"""UPLOAD_PACK.txt for the Sarangapani 'rise' Short."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from sp_short_data import SHORTS
PERU = r"D:\Claude Project\Perumal"
S = SHORTS[1]; slug = S["slug"]
PLACE = ("கும்பகோணம் சாரங்கபாணி கோயில். நூற்று எட்டு திவ்ய தேசங்களில் ஒன்று. கோமளவல்லித் தாயாரை மணக்க, பெருமாள் வில்லேந்தி, தேரில் வைகுண்டத்திலிருந்து இறங்கி வந்தார் என்கிறது தல புராணம். "
         "கருவறையே தேர் வடிவில் அமைந்த இந்தக் கோயில், பல ஆழ்வார்களால் பாடப்பட்டது. கும்பகோணத்தை, பழைய இலக்கியம் திருக்குடந்தை என்று போற்றுகிறது.")
FULL = ("முழு வீடியோவில் இந்தக் கோயிலின் ஏழு அதிசயங்களைச் சொல்லியிருக்கிறோம்: வானைத் தொடும் பன்னிரண்டு அடுக்கு ராஜகோபுரம், தாமரையில் பிறந்த கோமளவல்லித் தாயார், ஆராவமுதன், கல்லில் ஓடும் தேர், ஆறு மாதத்துக்கு ஒரு வாசல், "
        "பக்தருக்காக மகனாக வந்த இறைவன், மற்றும் பதினொரு பாசுரங்களிலிருந்து மீண்ட நாலாயிரம் பாடல்கள். இந்த Short அதன் ஒரு சிறு பகுதி மட்டுமே.")
OUTRO = "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய... எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலுக்கும் ஒரு கதை இருக்கிறது, அதை உங்களுக்காகத் தேடிக் கொண்டு வருகிறோம்."
DISC = ("குறிப்பு: இந்த Short ஒரு முன்னோட்டம். இங்கே சொல்லப்படுபவை கோயில் மரபு மற்றும் தல புராணம் சொல்வதாகவே சொல்லப்படுகின்றன; வரலாற்றுச் சான்றுகள் என்று உறுதி செய்யப்பட்டவை அல்ல. "
        "காட்சிகள் கலைஞரின் கற்பனை (AI உதவியுடன் உருவாக்கப்பட்ட ஓவியக் காட்சிகள்) மற்றும் சில உண்மையான கோயில் புகைப்படங்கள்; குரலும் செயற்கையாக உருவாக்கப்பட்டது.")
TAGS = ["tamil temple", "temples", "ascension the sacred journey", "ascension tamil", "sarangapani temple", "sarangapani perumal", "kumbakonam temples", "kumbakonam",
        "perumal temple tamil", "108 divya desam", "divya desam tamil", "vishnu temples tamilnadu", "tamilnadu temples", "famous temples in tamilnadu", "temple stories tamil",
        "kovil varalaru", "temple mystery tamil", "tamil shorts", "shorts", "tamil devotional", "thirumazhisai alvar", "alvar story tamil", "reclining vishnu temple",
        "uthana sayana perumal", "aravamudhan", "komalavalli thayar"]
HASH = "#SarangapaniTemple #Kumbakonam #Perumal #ThirumazhisaiAlvar #DivyaDesam #TamilShorts #TempleMystery #KovilVaralaru #AscensionTheSacredJourney"
TITLES = [S["title"], "பக்தனின் குரலுக்காக எழுந்த இறைவன்! சாரங்கபாணி கோயில் ரகசியம் | Kumbakonam #Shorts",
          "திருமழிசை ஆழ்வார் கேட்ட கேள்வி... பெருமாள் என்ன செய்தார்? | Sarangapani Temple #Shorts"]
paras = ["உலகைக் காக்கும் இறைவனிடம் ஒரு பக்தர் சொன்னார்: எழுந்து பேசு! கும்பகோணம் சாரங்கபாணி கோயிலில், பெருமாள் படுத்த கோலத்தில் இருக்கிறார்; ஆனால் முழுமையாகப் படுக்கவில்லை, எழ முயல்வது போல் இருக்கிறார் என்று சொல்கிறார்கள்.",
         "இதன் பின்னால் ஒரு மரபுக் கதை இருக்கிறது. திருமழிசை ஆழ்வார் இந்தக் கோயிலுக்கு வந்தபோது, படுத்திருக்கும் இறைவனை அன்புடன் கேட்டார்: நடந்து வந்த களைப்பா? ஏன் படுத்திருக்கிறீர்கள்? எழுந்து பேசுங்கள்! அந்த அன்புக் குரலைக் கேட்டு, இறைவன் எழ முயன்றார் என்கிறது மரபு.",
         "இதே கோயிலைப் பற்றிப் பக்தர்கள் சொல்லும் இன்னொரு நெகிழ்ச்சியான கதை: வாரிசே இல்லாத ஒரு பக்தருக்கு, இறைவனே மகனாக வந்து, இறுதிச் சடங்கையும் செய்தார் என்பது. அந்த பக்தர் யார், இறைவன் ஏன் அப்படிச் செய்தார் என்பதைப் பற்றி முழு வீடியோவில் சொல்கிறோம்."]
topics = ["படுத்த கோலத்தில் எழ முயலும் பெருமாள்", "திருமழிசை ஆழ்வாரின் அன்புக் கேள்வி", "பக்தருக்காக மகனாக வந்த இறைவன்", "கருவறையே தேர் வடிவில்"]
tags = TAGS; tags_s = ", ".join(tags)
en = "; ".join(e for _, e, _ in S["lines"][:6])
desc = (f"{S['cover']} 🔥 {S['title']}\n\n" + "\n\n".join(paras) + "\n\n" + PLACE + "\n\n" + FULL + "\n\n"
        "முக்கிய தலைப்புகள்:\n" + "\n".join("• " + t for t in topics) + "\n\n"
        "▶️ முழு வீடியோ (இந்த Short-க்குக் கீழே இணைக்கப்பட்டுள்ளது): [LONG VIDEO LINK]\n\n"
        "👉 Subscribe செய்யுங்கள் | Like | Comment | Share\n\n" + OUTRO + "\n\n" + DISC + "\n\n🌐 English: " + en + "\n\n" + HASH + "\n")
assert all(len(t) <= 100 for t in TITLES), [len(t) for t in TITLES]
assert 25 <= len(tags) <= 27, len(tags)
assert 2400 <= len(desc) <= 3000, len(desc)
pin = "உங்கள் குரலுக்கு இறைவன் எழுந்து வந்த அனுபவம் ஏதாவது உண்டா? கமெண்டில் பகிருங்கள்! 👇"
out = [f"# UPLOAD PACK - Sarangapani {slug}: {S['cover']}", "", f"FILES: {slug}.mp4 | {slug}.ta.srt | {slug}.en.srt | cover_{slug}_1080x1920.jpg", "",
       "TITLES (<= 100 chars; #1 matches the cover hook)"] + [f"  {i}. {t}   [{len(t)} chars]" for i, t in enumerate(TITLES, 1)] + [
       "", f"DESCRIPTION ({len(desc)} chars)", "-" * 40, desc, "-" * 40, "", f"TAGS ({len(tags)} tags, {len(tags_s)} chars)", tags_s, "",
       "PINNED COMMENT (post, then Pin)", pin + "\n▶️ முழு வீடியோ: [LONG VIDEO LINK]", "",
       "TEASER CHECK: one mini-story from the long video (wonder 3) + a tease of wonder 6; does NOT answer who the devotee was. Not a repeat of the 4000-songs / gates / stone-chariot / Pathala Shorts.",
       "STUDIO CHECKLIST: set the Sarangapani long video as the Related video (NbjX76lFfH8). Altered/synthetic content = YES. Language Tamil. Upload .ta.srt and .en.srt. Set the cover as the Shorts thumbnail. Replace [LONG VIDEO LINK]. Have a native Tamil speaker check the wording.", ""]
open(os.path.join(PERU, slug, "UPLOAD_PACK.txt"), "w", encoding="utf-8").write("\n".join(out))
print(len(desc), len(tags), [len(t) for t in TITLES])
