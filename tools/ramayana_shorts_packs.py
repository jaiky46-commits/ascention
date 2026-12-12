# -*- coding: utf-8 -*-
"""UPLOAD_PACK.txt for each Ramayana South Part 1 Short (titles, description, tags, pinned question) per UPLOAD_STANDARD.md."""
import os, sys
sys.stdout.reconfigure(encoding='utf8')
P = r"D:\Claude Project\Ascension\ramayana-south-part1\shorts"
OUTRO = ("இப்படிப்பட்ட கோயில் வரலாறுகள், மரபுக் கதைகள் மற்றும் பதிவுகளை, மரபு எது, பதிவு எது என்று பிரித்துச் சொல்லும் வீடியோக்களுக்கு, Ascension – The Sacred Journey சேனலை "
         "Subscribe செய்யுங்கள். புதிய கோயில் வீடியோ ஒவ்வொரு வாரமும்.")
DISC = ("குறிப்பு: இந்த Short ஒரு முன்னோட்டம். \"மரபு\" என்று சொல்லப்படுவது கோயில் மரபுக் கதை; \"பதிவு\" என்று சொல்லப்படுவது கல்வெட்டு, நூல்கள் சொல்வது. உறுதி செய்ய முடியாதவற்றை உறுதியில்லை என்றே சொல்லியிருக்கிறோம். "
        "காட்சிகள் AI மூலம் உருவாக்கப்பட்ட ஓவியங்கள் (கலைஞரின் கற்பனை); உண்மையான புகைப்படங்கள் அல்ல. குரல் AI மூலம் உருவாக்கப்பட்டது. ஆங்கில மற்றும் தமிழ் வசன வரிகள் இணைக்கப்பட்டுள்ளன.")
FULL = ("முழு விடை, இந்த Short-க்கு இணைக்கப்பட்ட நீண்ட வீடியோவில்: \"ஒரு பறவை இரண்டு இடங்களில் விழுந்தது எப்படி?! ராமன் தெற்கே வந்த பாதை\" (பாகம் 1). "
        "அதில் பத்ராசலம், லேபாட்சி, வைத்தீஸ்வரன் கோயில், ஹம்பி, திருப்புல்லாணி ஆகிய ஐந்து கோயில்களையும், ஒவ்வொன்றிலும் மரபு என்ன, பதிவு என்ன என்று பிரித்துப் பார்க்கிறோம். "
        "இரண்டாம் பாகத்தில் மீதி ஐந்து கோயில்கள்.")
BASE = ["tamil temple", "temples", "ascension the sacred journey", "ascension tamil", "ramayana south india", "rama temples south india", "ramayana tamil",
        "tamilnadu temples", "temple documentary tamil", "tamil spiritual", "tamil shorts", "tradition vs record", "temple mystery tamil", "kovil varalaru",
        "south india temples", "ராமாயணம்", "தமிழ் கோயில்", "கோயில் வரலாறு"]
HASH = "#Shorts #Ramayana #RamarTemples #TamilTemples #KovilVaralaru #TempleMystery #AscensionTheSacredJourney #TamilSpiritual #SouthIndiaTemples"
S = {
    1: dict(
        titles=["ஒரே பறவை, இரண்டு ஊர்கள்?! ஜடாயு எங்கே விழுந்தார்? | Jatayu Lepakshi Vaitheeswaran Koil",
                "இரண்டு மாநிலங்கள், ஒரே பறவை! யார் சொல்வது உண்மை? | Ramayana South Temples",
                "லேபாட்சியா? புள்ளிருக்குவேளூரா? ஜடாயு கதை | Jatayu Fall Place"],
        hook="ராவணனை எதிர்த்த ஜடாயு கழுகு எங்கே விழுந்தது? ஆந்திராவின் லேபாட்சி ஒன்று சொல்கிறது, தமிழ்நாட்டின் புள்ளிருக்குவேளூர் (வைத்தீஸ்வரன் கோயில்) இன்னொன்று சொல்கிறது.",
        pts=["லேபாட்சி மரபு: காயம்பட்ட பறவையை ராமன் கண்டு \"லே பக்ஷி, எழுந்திரு\" என்றான் என்பது ஒரு பெயர் விளக்கம்; ஆய்வாளர்கள் உறுதி செய்யவில்லை.",
             "புள்ளிருக்குவேளூர் மரபு: ராமனும் இலக்குவனும் ஜடாயுவுக்கு இறுதிக் கடன் செய்தார்கள்; ஜடாயு குண்டம் என்ற தீர்த்தம் உண்டு.",
             "லேபாட்சியில் பாறை மேல் பறவை போன்ற ஒரு சிலை; அது ஜடாயு என்கிறார்கள்.",
             "இரண்டு இடத்திலும் மரபு உண்டு; அந்தக் காலத்து நேரடிப் பதிவு இல்லை."],
        q="ஜடாயு விழுந்த இடம் ஆந்திராவின் லேபாட்சியா, தமிழ்நாட்டின் வைத்தீஸ்வரன் கோயிலா, அல்லது இரண்டும் கதையா? உங்கள் ஊர் மரபு என்ன சொல்கிறது?",
        extra=["jatayu", "lepakshi temple", "lepakshi jatayu", "vaitheeswaran koil", "pullirukkuvelur", "jatayu kundam", "veerabhadra temple lepakshi"],
        key="ஜடாயு, லேபாட்சி, புள்ளிருக்குவேளூர், வைத்தீஸ்வரன் கோயில், ஜடாயு குண்டம், ராமாயணம்"),
    2: dict(
        titles=["அரசு பணத்தில் கோயில்! சிறை! கோபண்ணா கதை | Bhadrachalam Gopanna Ramadasu",
                "கடவுளிடம் கணக்குக் கேட்ட அதிகாரி?! பத்ராசலம் | Bhadrachalam Temple",
                "பலுகே பங்காரமாயெனா பாடல் பிறந்த கதை? | Paluke Bangaramayena"],
        hook="ஒரு வரி வசூலிப்பவர், கோல்கொண்டா அரசின் வருவாயைக் கோயிலுக்குச் செலவு செய்ததால் சிறை என்கிறது மரபு. அவர் கஞ்சர்ல கோபண்ணா, பின்னாளில் பத்ராசல ராமதாசர்.",
        pts=["பத்ராசலம், தெலங்கானா, கோதாவரிக் கரை; ராமன் குடிசை அமைத்த இடம் என்று மக்கள் நம்புகிறார்கள் (மரபு).",
             "பதிவு: கோபண்ணா பதினேழாம் நூற்றாண்டு, கோல்கொண்டா அரசின் வருவாய் அதிகாரி; கோயிலைக் கட்டினாரா, பழுது பார்த்தாரா என்பதில் குறிப்புகள் ஒன்றுபடவில்லை.",
             "சிறை ஆண்டுகள்: சில நூல்கள் ஒரு கணக்கு, சில வேறு கணக்கு; அதுவும் உறுதியில்லை.",
             "அவர் பாடல்கள் இன்றும் பாடப்படுகின்றன; \"பலுகே பங்காரமாயெனா\" ஒரு பிரபலப் பாடல்; இங்கே சொல்லப்படுவது மொழிபெயர்ப்பு அல்ல, பாடலின் உணர்வு.",
             "விடுதலைக் கதைக்கு வரலாற்று ஆதாரம் இல்லை என்று வரலாற்றாசிரியர்கள் குறிப்பிடுகிறார்கள்."],
        q="அரசு நிதியைத் தொட்ட ஒருவர் இன்றும் பாடப்படுகிறார். குற்றவாளியா, பக்தரா? உங்கள் கருத்து என்ன? பத்ராசலம் போயிருக்கிறீர்களா?",
        extra=["bhadrachalam temple", "bhadrachalam ramadasu", "kancherla gopanna", "paluke bangaramayena", "golconda", "godavari temple", "telangana temples"],
        key="பத்ராசலம், கோபண்ணா, ராமதாசர், பலுகே பங்காரமாயெனா, கோல்கொண்டா, கோதாவரி"),
    3: dict(
        titles=["தொங்கும் தூணின் அடியில் துணி? லேபாட்சி | Lepakshi Hanging Pillar",
                "தரையைத் தொடாத கல் தூண்! எந்தக் கோயில்? | Lepakshi Temple Mystery",
                "லேபாட்சி: சிவன் கோயில், ராமாயணப் பெயர் | Lepakshi Veerabhadra Temple"],
        hook="கூரையிலிருந்து தொங்கும் ஒரு கல் தூண், தரையைத் தொடவில்லை, அடியில் துணியை நுழைத்து இழுக்கலாம் என்கிறார்கள். இது ஆந்திராவின் லேபாட்சி வீரபத்திரர் கோயில்.",
        pts=["கோயில் விஜயநகர காலத்தில் கட்டப்பட்டது; ஆண்டு பற்றிய கருத்துகள் வேறுபடுகின்றன; பெரும்பாலும் ஆயிரத்து ஐந்நூற்று முப்பதுகள் என்கிறார்கள்.",
             "கட்டியவர்கள் விருபண்ணா, வீரண்ணா என்று குறிப்புகள் சொல்கின்றன.",
             "துணி நுழைக்கலாம் என்பது வழிகாட்டிகளின் கூற்று; நாங்கள் சோதித்த பதிவு அல்ல. தூண் எப்படி நிற்கிறது என்பது இன்றும் விவாதத்தில் உள்ளது.",
             "ஒரே பாறையில் செதுக்கிய பெரிய நந்தி; வெளியே பறவை போன்ற சிலை, அது ஜடாயு என்கிறார்கள்.",
             "விருபண்ணா பற்றிய சிவப்புக் கறைக் கதை வாய்மொழிக் கதை; ஆதாரம் காட்ட முடியவில்லை."],
        q="லேபாட்சி தொங்கும் தூணை நேரில் பார்த்திருக்கிறீர்களா? துணி உண்மையில் போனதா? உங்கள் அனுபவத்தைக் கீழே எழுதுங்கள்.",
        extra=["lepakshi", "lepakshi hanging pillar", "lepakshi temple", "veerabhadra temple", "monolithic nandi lepakshi", "virupanna", "vijayanagara temples"],
        key="லேபாட்சி, தொங்கும் தூண், வீரபத்திரர் கோயில், ஒற்றைப் பாறை நந்தி, ஜடாயு சிலை, விஜயநகரம்"),
    4: dict(
        titles=["ஆயுதம் இருந்தும் புல்லில் படுத்த ராமன்! ஏன்? | Thirupullani Dharbasayana Rama",
                "கடலின் முன் படுக்கை! திருப்புல்லாணி | Thiruppullani Temple",
                "ராமன் முதலில் அம்பு எய்யவில்லை! ஏன்? | Rama Sea Surrender"],
        hook="இலங்கைக்குப் போக வேண்டும், முன்னால் கடல். ராமன் முதலில் அம்பு எய்யவில்லை; தர்ப்பைப் புல்லில் படுத்து, கடல் அரசனை வேண்டினான் என்கிறது திருப்புல்லாணி மரபு.",
        pts=["திருப்புல்லாணி, ராமநாதபுரம் அருகே; தர்ப்ப சயன ராமர் சன்னதி, கடலை நோக்கிய கோலம்.",
             "மூன்று நாட்கள் என்று பல நூல்கள், ஏழு நாட்கள் என்று சில நூல்கள்; எண்ணிக்கை வேறுபடுகிறது.",
             "\"புல்லணை\" என்பதிலிருந்து திருப்புல்லாணி என்ற பெயர் வந்தது என்பது ஒரு விளக்கம் மட்டுமே.",
             "பதிவு: நூற்றெட்டு திவ்ய தேசங்களில் ஒன்று; திருமங்கை ஆழ்வார் பாடியது. கல்வெட்டு ஆண்டுகள், கட்டுமான ஆண்டு உறுதியில்லை.",
             "கடல் பதில் சொன்னதா? அந்தப் பகுதி இரண்டாம் பாகத்தில்."],
        q="ஆயுதம் இருந்தும் முதலில் வேண்டிக்கொண்ட ராமனை நீங்கள் எப்படிப் பார்க்கிறீர்கள்? பணிவா, உத்தியா? திருப்புல்லாணி போயிருக்கிறீர்களா?",
        extra=["thirupullani", "thiruppullani temple", "dharbasayana rama", "adi jagannatha perumal", "ramanathapuram temples", "108 divya desam", "thirumangai alvar"],
        key="திருப்புல்லாணி, தர்ப்ப சயன ராமர், ஆதி ஜகந்நாதர், திருமங்கை ஆழ்வார், நூற்றெட்டு திவ்ய தேசம், கடல்"),
}
COV = {1: ("பறவை எங்கே விழுந்தது?!", "ram1_01_jatayu_falls"), 2: ("சிறையில் ஏன்?!", "ram1_16_dungeon_light"),
       3: ("தொங்கும் தூணின் ரகசியம்?!", "ram1_31_hanging_pillar"), 4: ("ராமன் ஏன் படுத்தான்?!", "ram1_57_bow_laid_down")}
for n, d in S.items():
    tags = (BASE + d["extra"])[:27]
    desc = (d["hook"] + "\n\n" + "இந்த Short-ல் என்ன சொல்கிறோம்:\n" + "\n".join("- " + p for p in d["pts"]) + "\n\n" + FULL + "\n\n" +
            "முக்கிய தலைப்புகள்: " + d["key"] + "\n\n" + DISC + "\n\n" + OUTRO + "\n\n" +
            "English summary: A teaser from the Ascension series on Ramayana temples of South India. Each claim is labelled as temple tradition or as historical record, and anything we could not confirm is said to be unconfirmed. "
            "The full video is linked with this Short.\n\n" + "Keywords: " + ", ".join(tags) + "\n\n" + HASH)
    txt = f"""UPLOAD PACK - Ramayana South Part 1 SHORT {n} (Tamil, 9:16)
Channel: Ascension - The Sacred Journey | Slug: ramayana-south-part1-short-{n}
Video: D:\\Claude Project\\Ascension\\ramayana-south-part1\\shorts\\short{n}\\ramayana-south-part1-short-{n}.mp4
Captions: ramayana-south-part1-short-{n}.ta.srt and .en.srt (upload both). Cover: cover_1080x1920.jpg (still {COV[n][1]}).
Standard: UPLOAD_STANDARD.md | Upload by hand in YouTube Studio only.

====================================================================
1. TITLE (max 100 chars) - copy one
====================================================================
RECOMMENDED (A): {d['titles'][0]}
ALT B: {d['titles'][1]}
ALT C: {d['titles'][2]}
Cover hook (2-4 words, shows the question, never the answer): {COV[n][0]}

====================================================================
2. DESCRIPTION (paste whole block; {len(desc)} chars)
====================================================================
{desc}

====================================================================
3. TAGS ({len(tags)}; paste comma-separated)
====================================================================
{", ".join(tags)}

====================================================================
4. PINNED COMMENT (post, then Pin)
====================================================================
{d['q']}

====================================================================
5. LINK THE LONG VIDEO
====================================================================
Pin the Part 1 long video via "Related video" in Studio. CTA in the Short says only that the full video is linked. Do not link any other temple's video.

====================================================================
6. UPLOAD CHECKLIST
====================================================================
[ ] Tick "altered or synthetic content" = YES (AI voice + AI-generated visuals)
[ ] Audience: not made for kids; Category: Travel & Events (or Education)
[ ] Upload .ta.srt AND .en.srt; defaultLanguage = ta, defaultAudioLanguage = ta
[ ] Set cover as the thumbnail (cover_1080x1920.jpg)
[ ] Paste the Part 1 long video as the Related video
[ ] Check description length (2.4-3k) after pasting any extra links
"""
    open(os.path.join(P, f"short{n}", "UPLOAD_PACK.txt"), "w", encoding="utf8").write(txt)
    print(n, "desc", len(desc), "tags", len(tags))
