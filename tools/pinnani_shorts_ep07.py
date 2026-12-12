r"""Pinnani Ep 7 (Apple iPhone, Rs 99,900) - four teaser Shorts. Uses pinnani_shorts as P (cover/brief/upload are P's),
with P.SHORTS replaced by the dict below. Slugs pinnani-apple-teaser-1..4 ; output\<slug> -> D:\Claude Project\Pinnani\ep07-apple\shorts\<slug>.

    .venv\Scripts\python tools\pinnani_shorts_ep07.py cover   [slug-prefix]
    .venv\Scripts\python tools\pinnani_shorts_ep07.py brief   [slug-prefix]
    .venv\Scripts\python tools\pinnani_shorts_ep07.py pack    (writes ep07-apple\shorts\UPLOAD_PACK.txt; no render needed)
    .\mv.cmd --config config_pinnani_shorts.json all briefs\<slug>.json        (LATER, one at a time)
    .venv\Scripts\python tools\make_en_srt.py --config config_pinnani_shorts.json <slug>
    .venv\Scripts\python tools\pinnani_shorts_ep07.py upload  (youtube_upload.txt, after the mp4 exists)

TEASER RULES (never reveal): no GST/retailer/Apple rupee split, no 2.25 % assembler margin, no 27 % / 37 %, no "services" name,
no 42 %. Estimates (retailer 8 %, Apple gross ~37 % on a phone) are only ever labelled as estimates and are NOT stated in the Shorts.
Price line: Rs 99,900 per Apple India's page, was Rs 82,900 at launch. Only Flow C images (never the P photos). No Apple logo is shown.
"""
import json
import os
import sys

import pinnani_shorts as P

E = "D:/Claude Project/Pinnani/ep07-apple/flow/"
CTA, CTA_EN, OUTRO, OUTRO_EN, OUTRO_CARD = P.CTA, P.CTA_EN, P.OUTRO, P.OUTRO_EN, P.OUTRO_CARD
bg, card = P.bg, P.card
RELATED = "Ep 7: Apple iPhone price long video (ep07-apple.mp4)"
PRICE_EN = "Rs 99,900 per Apple India's page, was Rs 82,900 at launch"


def c(n):
    return E + f"C{n:02d}.png"


# ---- shared description blocks (Tamil + English) ----
NOTE = (
    "\n\nஇந்த Short பற்றி:\n"
    "• விலை: ஆப்பிள் இந்தியா பக்கத்தில் இன்றைய விலை ₹99,900; வெளியீட்டின்போது ₹82,900 (ஐபோன் 17, 256 GB).\n"
    "• இந்த Short ஒரு கேள்வியை மட்டும் கேட்கிறது. முழு கணக்கும் விடையும் இணைக்கப்பட்டுள்ள முழு வீடியோவில் உள்ளன.\n"
    "• முழு வீடியோவில் சொல்லப்படும் கடைக்காரர் பங்கு, ஆப்பிளின் லாப சதவீதம் போன்றவை எங்கள் மதிப்பீடுகள் "
    "(ESTIMATE); அவை ஆப்பிளின் அதிகாரப்பூர்வ ஐபோன் கணக்குகள் அல்ல. அதை அங்கே தெளிவாகச் சொல்லியிருக்கிறோம்.\n"
    "• கார்த்திக் ஒரு உதாரணக் கதாபாத்திரம் மட்டுமே; உண்மையான நபர் அல்ல.\n"
    "• படங்கள் அனைத்தும் AI மூலம் உருவாக்கிய விளக்கப் படங்கள் (Google Flow). உண்மையான காட்சிகள் அல்ல. "
    "எந்த நிறுவனத்தின் லோகோவும் காட்டப்படவில்லை.\n"
    "• குரல்: AI குரல் (Surya).\n\n"
    "About this Short:\n"
    f"• Price: {PRICE_EN} (iPhone 17, 256 GB).\n"
    "• This Short asks one question only. The full numbers and the answer are in the linked full video "
    "(tap the link above the title).\n"
    "• Figures such as the retailer's share and Apple's profit percentage on a phone, as used in the full video, "
    "are our ESTIMATES, not Apple's official iPhone numbers, and they are labelled as estimates there.\n"
    "• Karthik is an illustrative character, not a real person.\n"
    "• All pictures are AI-generated illustrations (Google Flow), not real footage, and no company logo is shown.\n"
    "• Voice: AI voice (Surya).\n\n"
    "பின்னணி (Pinnani) சேனலில், ஒவ்வொரு பிராண்டின் விலைக்குப் பின்னால் உள்ள பணத்தின் பாதையையும், ஒவ்வொரு வெற்றி "
    "வீழ்ச்சிக்குப் பின்னால் உள்ள கதையையும் தமிழில் எளிமையாகச் சொல்கிறோம். வாரத்துக்கு இரண்டு முழு வீடியோக்கள், "
    "இரண்டு Shorts. Subscribe செய்யுங்கள், அடுத்த கதையைத் தவறவிடாதீர்கள்.\n"
    "On Pinnani we explain, in simple Tamil, where the money in a price really goes and the story behind every rise "
    "and fall. Subscribe so you do not miss the next story."
)

BASE_TAGS = ["iphone price tamil", "iphone 17 price india", "apple tamil", "iphone 17 tamil", "apple iphone case study",
             "business case study tamil", "case study tamil", "pinnani", "பின்னணி", "ஐபோன்", "Shorts"]
HASHTAGS = "#Shorts #iPhone17 #Apple #CaseStudyTamil #Pinnani"


def desc(ta, en):
    return ta + "\n" + en + NOTE


SHORTS = {
    # ---------- 1. same phone, Rs 17,000 more ----------
    "pinnani-apple-teaser-1": {
        "related": RELATED,
        "title": "ஒரே போன்… ₹17,000 கூடுதல்! அந்த பணம் எங்கே போச்சு?! 📱 | iPhone 17 #Shorts",
        "cover": {"image": c(17), "bias_x": 0.55, "y": 150, "kicker": "ஐபோன் கதை",
                  "lines": [("ஒரே போன்", "yellow", 230), ("17,000 ரூபாய் கூடுதல்", "slash", 112), ("எங்க போச்சு?!", "yellow", 150)]},
        "desc": desc(
            "ஐபோன் 17, 256 GB. வெளியீட்டின்போது ₹82,900. இன்று ஆப்பிள் இந்தியா பக்கத்தில் ₹99,900. அதே மாடல், அதே சேமிப்பு, "
            "ஆனால் விலை ₹17,000 ஏறியிருக்கிறது; அதாவது 20 சதவீதத்துக்கு மேல். ஒரு உதாரணத்துக்கு, ஒரு வருடம் மாதம் மாதம் "
            "சேர்த்து வைத்த கார்த்திக் கடையில் விலைச் சீட்டைப் பார்க்கிறார். அந்த கூடுதல் பணம் யார் கைக்குப் போகிறது? "
            "அரசாங்கமா, கடைக்காரரா, ஆப்பிளா? விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.",
            "iPhone 17, 256 GB: Rs 82,900 at launch, Rs 99,900 today on Apple India's page. Same model, same storage, "
            "Rs 17,000 (over 20 percent) more. For example, Karthik saved month by month for a year and now stares at the "
            "price tag. Where does that extra money go: the government, the shopkeeper, Apple? The answer is in the linked "
            "full video (tap the link above the title)."),
        "pin": "நீங்க கடைசியா வாங்கின போன்ல, விலை ஏறினப்போ உங்களுக்கு என்ன தோணிச்சு? 📱👇 அந்த ₹17,000 யாருக்கு போகுதுன்னு உங்க யூகம் என்ன? விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": HASHTAGS + " #iPhonePrice",
        "tags": BASE_TAGS + ["iphone price hike india", "iphone 17 price hike", "same phone higher price", "iphone 99900",
                             "where does iphone price go", "ஐபோன் விலை", "ஐபோன் 17 விலை", "iphone price breakdown",
                             "gst on iphone", "apple india price", "smartphone price india", "apple margin tamil",
                             "iphone cost explained", "tamil money story"],
        "cues": [
            ("ஒரே போன். ஒரு மாற்றமும் இல்ல. ஆனா விலை, பதினேழாயிரம் ரூபாய் ஏறிடுச்சு!",
             "The same phone. No change at all. But the price jumped by seventeen thousand rupees!",
             card("பதினேழாயிரம் ரூபாய் எங்க போச்சு?!", c(17), 0.9, 0.5)),
            ("ஐபோன் பதினேழு. வெளியீட்டுல எண்பத்து இரண்டாயிரத்து தொள்ளாயிரம் ரூபாய். இன்னைக்கு, தொண்ணூற்றொன்பதாயிரத்து தொள்ளாயிரம் ரூபாய். இது ஆப்பிள் இந்தியா பக்கத்துல இருக்கற விலை.",
             f"iPhone 17. At launch, eighty-two thousand nine hundred rupees. Today, ninety-nine thousand nine hundred rupees ({PRICE_EN}).",
             bg(c(1), 0.5)),
            ("அதே மாடல். அதே சேமிப்பு. இருபது சதவீதத்துக்கு மேல கூடுதல்.",
             "The same model. The same storage. More than twenty percent higher.", bg(c(4), 0.5)),
            ("ஒரு உதாரணத்துக்கு, ஒரு வருஷமா மாசம் மாசம் சேர்த்து வெச்ச கார்த்திக், கடையில விலை சீட்டை பார்க்கறாரு.",
             "For example, Karthik, who saved month by month for a year, looks at the price tag in the shop.", bg(c(3), 0.5)),
            ("அந்த பதினேழாயிரம் ரூபாய், ஒரே கைக்கு போகல. பல கைகளுக்கு பிரியுது.",
             "That seventeen thousand rupees does not go to one hand. It splits across many hands.", bg(c(2), 0.5)),
            ("அரசாங்கத்துக்கா? கடைக்காரருக்கா? ஆப்பிளுக்கா? இதுக்கு ஆப்பிள் இன்னும் அதிகாரப்பூர்வ விளக்கம் கொடுக்கல.",
             "To the government? The shopkeeper? Apple? Apple has still not given an official explanation.", bg(c(18), 0.5)),
            ("அந்த பணம் யார் பாக்கெட்டுக்கு போச்சு? வாங்க, அந்த விலையை உடைச்சு பார்ப்போம்.",
             "Whose pocket did that money land in? Let us break that price open.", bg(c(7), 0.5)),
            (CTA, CTA_EN, bg(c(25), 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, c(24), 0.9)),
        ],
    },
    # ---------- 2. how much does Apple itself keep ----------
    "pinnani-apple-teaser-2": {
        "related": RELATED,
        "title": "₹99,900-ல ஆப்பிள் கையில எவ்வளவு மிஞ்சும்?! 💰 | iPhone 17 #Shorts",
        "cover": {"image": c(2), "bias_x": 0.5, "y": 1010, "kicker": "ஐபோன் கதை",
                  "lines": [("99,900 ரூபாய்", "yellow", 215), ("ஆப்பிள் கையில்", "slash", 120), ("எவ்வளவு?!", "yellow", 230)]},
        "desc": desc(
            "ஒரு ஐபோன் 17-க்கு நீங்கள் கொடுக்கும் ₹99,900. அதில் ஆப்பிளின் கையில் உண்மையில் எவ்வளவு நிற்கிறது? ஒரு பகுதி அரசாங்கத்துக்கு. "
            "ஒரு பகுதி கடைக்காரருக்கு. அப்புறம் பாகங்கள், அசெம்பிளி, கப்பல் செலவு. ஆப்பிள் ஐபோனுக்கு மட்டும் தனியாக லாபத்தைச் சொல்வதில்லை. "
            "அதனால் இதை மதிப்பீடாகவே பார்க்க வேண்டும். ஒவ்வொரு நூறு ரூபாயிலும் ஆப்பிள் கையில் எத்தனை ரூபாய்? "
            "விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.",
            "Of the Rs 99,900 you pay for an iPhone 17, how much does Apple itself keep? Part goes to the government, part to the "
            "shopkeeper, then parts, assembly and shipping. Apple does not publish a profit figure for the iPhone alone, so any "
            "split is an estimate. Out of every hundred rupees, how many stay with Apple? The answer is in the linked full video "
            "(tap the link above the title)."),
        "pin": "₹99,900-ல ஆப்பிள் கையில எவ்வளவு நிக்கும்னு நினைக்கிறீங்க? 💰👇 உங்க யூகத்தை ரூபாய்ல சொல்லுங்க. விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": HASHTAGS + " #AppleProfit",
        "tags": BASE_TAGS + ["apple profit per iphone", "apple profit tamil", "how much does apple earn", "iphone margin india",
                             "iphone cost vs price", "iphone profit estimate", "apple gross margin", "apple india profit",
                             "ஆப்பிள் லாபம்", "ஐபோன் லாபம்", "iphone 17 cost", "iphone price explained", "iphone business tamil",
                             "money trail tamil"],
        "cues": [
            ("தொண்ணூற்றொன்பதாயிரத்து தொள்ளாயிரம் ரூபாய். இதுல ஆப்பிள் கையில எவ்வளவு மிஞ்சும்?",
             "Ninety-nine thousand nine hundred rupees. How much of it stays in Apple's hands?",
             card("ஆப்பிள் கையில எவ்வளவு?!", c(2), 1.0, 0.5)),
            ("ஐபோன் பதினேழு, ஆப்பிள் இந்தியா பக்கத்துல இதுதான் விலை.",
             f"The iPhone 17: this is the price on Apple India's page ({PRICE_EN}).", bg(c(1), 0.5)),
            ("இதுல ஒரு பகுதி, ஆப்பிளுக்கோ கடைக்காரருக்கோ கிடையாது. அது நேரா வேற இடத்துக்கு போயிடும்.",
             "One part of it belongs to neither Apple nor the shopkeeper. It goes straight somewhere else.", bg(c(5), 0.5)),
            ("கடைக்காரருக்கும் ஒரு பங்கு இருக்கு. அதை ஆப்பிள் சொல்றதில்ல. செய்தி அறிக்கைகள்தான் ஒரு மதிப்பீடு சொல்லுது.",
             "The shopkeeper gets a share too. Apple does not state it. Only news reports give an estimate.", bg(c(6), 0.5)),
            ("அப்புறம் பாகங்கள். அசெம்பிளி. கப்பல் செலவு.",
             "Then parts. Assembly. Shipping.", bg(c(15), 0.5)),
            ("ஆப்பிள் தன்னோட ஆண்டறிக்கையில ஒரு லாப சதவீதம் சொல்லுது. ஆனா ஐபோனுக்கு மட்டும் தனியா சொல்றதில்ல.",
             "Apple's annual report gives a profit percentage. But not for the iPhone alone.", bg(c(13), 0.5)),
            ("அதனால, எந்த கணக்கும் ஒரு மதிப்பீடுதான். ஆனா அந்த மதிப்பீடு, உங்களை யோசிக்க வைக்கும்.",
             "So any split is only an estimate. But that estimate will make you think.", bg(c(14), 0.5)),
            ("நீங்க கொடுக்கற ஒவ்வொரு நூறு ரூபாயிலயும், ஆப்பிள் கையில எத்தனை ரூபாய் நிக்கும்?",
             "Out of every hundred rupees you pay, how many stay in Apple's hands?", bg(c(16), 0.5)),
            (CTA, CTA_EN, bg(c(25), 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, c(24), 0.9)),
        ],
    },
    # ---------- 3. made in Tamil Nadu: who earns what ----------
    "pinnani-apple-teaser-3": {
        "related": RELATED,
        "title": "தமிழ்நாட்டுல செய்யற ஐபோன்… லாபம் யாருக்கு?! 🏭 | iPhone Made in TN #Shorts",
        "cover": {"image": c(11), "bias_x": 0.5, "y": 1010, "kicker": "ஐபோன் கதை",
                  "lines": [("தமிழ்நாட்டுல", "yellow", 200), ("போன் செய்யறோம்", "slash", 115), ("லாபம் யாருக்கு?!", "yellow", 140)]},
        "desc": desc(
            "ஸ்ரீபெரும்புதூர் பக்கத்தில் ஃபாக்ஸ்கான். ஓசூரில் டாடா எலக்ட்ரானிக்ஸ். செய்தி அறிக்கைகளின்படி உலகில் தயாராகும் ஐபோன்களில் "
            "கிட்டத்தட்ட நாலில் ஒன்று இந்தியாவில் தயாராகிறது. நம் தமிழ்நாட்டு கைகள் செய்யும் போன் இது. ஆனால் அந்த போனில் "
            "லாபம் யாருக்கு? போனை அசெம்பிள் செய்யும் நிறுவனத்துக்கு எவ்வளவு, போனுக்குப் பெயர் வைத்தவருக்கு எவ்வளவு? "
            "விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.",
            "Near Sriperumbudur there is Foxconn, in Hosur there is Tata Electronics. News reports say roughly one in four "
            "iPhones in the world is now made in India. Tamil Nadu hands build this phone, but who earns the profit on it? "
            "How much does the company that assembles it earn, and how much does the company that owns the name earn? "
            "The answer is in the linked full video (tap the link above the title)."),
        "pin": "நம்ம தமிழ்நாட்டுல செய்யற போன்ல, அதிக லாபம் யாருக்குன்னு நினைக்கிறீங்க? 🏭👇 போனை செய்யறவங்களுக்கா, பேர் வெச்சவங்களுக்கா? விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": HASHTAGS + " #MakeInIndia #TamilNadu",
        "tags": BASE_TAGS + ["iphone made in tamil nadu", "foxconn sriperumbudur", "tata electronics hosur", "iphone made in india",
                             "foxconn tamil", "make in india iphone", "iphone assembly india", "contract manufacturing tamil",
                             "tamil nadu electronics", "ஃபாக்ஸ்கான்", "ஸ்ரீபெரும்புதூர்", "iphone export india",
                             "who earns on iphone", "assembler vs brand"],
        "cues": [
            ("தமிழ்நாட்டுல செய்யற ஐபோன். அதுல லாபம் யாருக்கு?",
             "An iPhone made in Tamil Nadu. Who earns the profit on it?",
             card("லாபம் யாருக்கு?!", c(11), 1.0, 0.5)),
            ("ஸ்ரீபெரும்புதூர் பக்கத்துல ஃபாக்ஸ்கான் தொழிற்சாலை. ஓசூர்ல டாடா எலக்ட்ரானிக்ஸ்.",
             "The Foxconn factory near Sriperumbudur. Tata Electronics in Hosur.", bg(c(8), 0.5)),
            ("செய்தி அறிக்கைகள்படி, உலகத்துல தயாராகற ஐபோன்கள்ல கிட்டத்தட்ட நாலுல ஒண்ணு, இந்தியாவுல தயாராகுது.",
             "According to news reports, roughly one in every four iPhones in the world is made in India.", bg(c(21), 0.5)),
            ("அதுல பெரும்பகுதி, வெளிநாட்டுக்கு ஏற்றுமதி ஆகுது.",
             "Most of it is exported abroad.", bg(c(9), 0.5)),
            ("ஆனா, போனை அசெம்பிள் பண்ற நிறுவனத்துக்கு கிடைக்கற லாபம், ஆச்சரியப்படற அளவுக்கு சின்னது.",
             "But the profit the assembling company earns is surprisingly small.", bg(c(10), 0.5)),
            ("போனுக்கு பேர் வெச்சவங்க கையில, அதைவிட பல மடங்கு.",
             "In the hands of the company that owns the name, it is many times more.", bg(c(12), 0.5)),
            ("நூறு ரூபாய் விற்பனைக்கு, செய்யறவங்களுக்கு எத்தனை ரூபாய்? பேர் வெச்சவங்களுக்கு எத்தனை?",
             "For every hundred rupees of sales, how many rupees go to those who make it, and how many to those who own the name?",
             bg(c(11), 0.5)),
            (CTA, CTA_EN, bg(c(25), 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, c(24), 0.9)),
        ],
    },
    # ---------- 4. is the phone even Apple's real business ----------
    "pinnani-apple-teaser-4": {
        "related": RELATED,
        "title": "ஆப்பிளோட உண்மையான பிசினஸ் போன் இல்லையா?! 🤯 | Apple #Shorts",
        "cover": {"image": c(23), "bias_x": 0.5, "y": 1010, "kicker": "ஆப்பிள் கதை",
                  "lines": [("ஆப்பிளோட பிசினஸ்", "yellow", 150), ("போன் இல்லை", "slash", 190), ("இன்னொன்றா?!", "yellow", 200)]},
        "desc": desc(
            "ஐபோன், வாட்ச், ஏர்பாட்ஸ், மேக்: எல்லாம் ஒரே பிராண்டில். ஆனால் ஆப்பிளின் கணக்கில் ஒவ்வொரு ரூபாயும் ஒரே மாதிரி "
            "லாபம் தருவதில்லை. அதன் ஒரு பிரிவு விற்பனையில் ஒரு பங்கு மட்டுமே. ஆனால் லாபத்தில் அதைவிடப் பெரிய பங்கு. "
            "அது எந்தப் பிரிவு? நீங்கள் வாங்கும் ₹99,900 போன் இந்தக் கதையில் எந்த இடத்தில் வருகிறது? "
            "விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.",
            "iPhone, watch, earbuds, Mac: all under one brand. But in Apple's books, not every rupee earns the same profit. "
            "One part of the business is only a slice of sales, yet a much bigger slice of profit. Which part is it, and where "
            "does the Rs 99,900 phone you buy fit in that story? The answer is in the linked full video (tap the link above the title)."),
        "pin": "ஆப்பிளோட உண்மையான லாபம் போன்ல இருந்து வருதா, வேற எதுல இருந்தாவது வருதான்னு நினைக்கிறீங்க? 🤯👇 விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": HASHTAGS + " #AppleBusiness",
        "tags": BASE_TAGS + ["apple real business", "apple business model tamil", "how apple makes money", "apple profit source",
                             "apple ecosystem tamil", "apple vs iphone business", "apple strategy tamil", "iphone is not the product",
                             "ஆப்பிள் பிசினஸ்", "apple watch airpods mac", "apple business case study", "brand power tamil",
                             "apple pricing power", "apple money tamil"],
        "cues": [
            ("ஆப்பிளோட உண்மையான பிசினஸ், போன் தானா?",
             "Is Apple's real business really the phone?",
             card("போன் இல்லை… இன்னொன்றா?!", c(23), 1.0, 0.5)),
            ("ஐபோன். வாட்ச். ஏர்பாட்ஸ். மேக். எல்லாம் ஒரே பிராண்டுல.",
             "iPhone. Watch. Earbuds. Mac. All under one brand.", bg(c(24), 0.5)),
            ("நீங்க தொண்ணூற்றொன்பதாயிரத்து தொள்ளாயிரம் ரூபாய் கொடுத்து, ஒரு போன் வாங்கறீங்க.",
             f"You pay ninety-nine thousand nine hundred rupees for one phone ({PRICE_EN}).", bg(c(1), 0.5)),
            ("ஆனா ஆப்பிளோட கணக்குல, ஒவ்வொரு ரூபாயும் ஒரே மாதிரி லாபம் தர்றதில்ல.",
             "But in Apple's books, not every rupee earns the same profit.", bg(c(20), 0.5)),
            ("அவங்களோட ஒரு பிரிவு, விற்பனையில ஒரு பங்குதான். ஆனா லாபத்துல, அதைவிட ரொம்ப பெரிய பங்கு.",
             "One part of their business is only a slice of sales. But a much bigger slice of profit.", bg(c(13), 0.5)),
            ("அது போன் இல்லை. அப்படின்னா அது என்ன?",
             "It is not the phone. So what is it?", bg(c(23), 0.5)),
            ("ஒருவேளை, நாம வாங்கற போன் மட்டுமே இந்த கதை இல்ல.",
             "Maybe the phone you buy is not the whole story.", bg(c(22), 0.5)),
            (CTA, CTA_EN, bg(c(25), 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, c(24), 0.9)),
        ],
    },
}

PACK_DIR = r"D:\Claude Project\Pinnani\ep07-apple\shorts"
FOOT = "பின்னணி – ஒவ்வொரு வெற்றிக்கும், ஒவ்வொரு வீழ்ச்சிக்கும் ஒரு பின்னணி உண்டு."
AI = "AI குரல்; AI-generated illustrations (Google Flow), not real footage."


def full_desc(sh):
    return f"{sh['desc']}\n\n{FOOT}\n\nℹ️ {AI}\n\n{sh['hashtags']}"


def check():
    for slug, sh in SHORTS.items():
        tags = ", ".join(sh["tags"])
        n = len(full_desc(sh))
        assert len(sh["title"]) <= 100, (slug, len(sh["title"]))
        assert 25 <= len(sh["tags"]) <= 27, (slug, len(sh["tags"]))
        assert len(tags) <= 500, (slug, len(tags))
        assert 2400 <= n <= 3000, (slug, n)
        assert len(set(t.lower() for t in sh["tags"])) == len(sh["tags"]), slug
        print(slug, "title", len(sh["title"]), "desc", n, "tags", len(sh["tags"]), len(tags), "chars")


def pack():
    check()
    parts = ["PINNANI EP 7 (Apple iPhone, Rs 99,900) - FOUR TEASER SHORTS - UPLOAD PACK",
             "Link each Short to: " + RELATED + "  (Studio -> Content -> Shorts -> Details -> Related video).",
             "Each Short: Language Tamil | Not made for kids | Altered/synthetic content: YES | subtitles .ta.srt + .en.srt.",
             "Rule: Shorts never reveal the answer. Estimates are only named as estimates. Price: " + PRICE_EN + ".", ""]
    for i, (slug, sh) in enumerate(SHORTS.items(), 1):
        tags = ", ".join(sh["tags"])
        parts += ["=" * 78, f"SHORT {i}: {slug}", "=" * 78,
                  f"COVER: {PACK_DIR}\\{slug}\\{slug}.thumb.jpg",
                  f"VIDEO (after render): {PACK_DIR}\\{slug}\\{slug}.mp4",
                  f"SUBTITLES: {slug}.ta.srt , {slug}.en.srt", "",
                  f"TITLE ({len(sh['title'])} chars):", sh["title"], "",
                  f"DESCRIPTION ({len(full_desc(sh))} chars):", full_desc(sh), "",
                  f"TAGS ({len(sh['tags'])} tags, {len(tags)} chars):", tags, "",
                  "HASHTAGS:", sh["hashtags"], "",
                  "PINNED COMMENT (post it yourself, then Pin):", sh["pin"], ""]
    os.makedirs(PACK_DIR, exist_ok=True)
    out = os.path.join(PACK_DIR, "UPLOAD_PACK.txt")
    open(out, "w", encoding="utf-8").write("\n".join(parts))
    print(out)


if __name__ == "__main__":
    os.chdir(P.ROOT)
    P.SHORTS = SHORTS
    P.ONLY = sys.argv[2] if len(sys.argv) > 2 else ""
    cmd = sys.argv[1]
    if cmd == "pack":
        pack()
    else:
        if cmd == "brief":
            check()
        {"cover": P.cover, "brief": P.brief, "upload": P.upload}[cmd]()
