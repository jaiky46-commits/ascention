"""Chidambaram Short Part 2 ("அது என்ன ரகசியம்?!"): builds briefs/chidambaram-rahasyam-2-short.json.
Teaser: question + clues + cliffhanger -> linked long video. Images are the existing Chidambaram stills.
    .\mv.cmd all briefs\chidambaram-rahasyam-2-short.json
"""
import json
A = "output/chidambaram-rahasyam-short/flow/"
B = "output/chidambaram/flow/"
OUTRO = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… "
         "எங்கள் சேனலை சப்ஸ்கிரைப் செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
# (id, tamil, english, image, bias_x, tag, card)
S = [
 ("s00", "அது என்ன ரகசியம்?!", "What is that secret?!", A+"cd_nataraja.jpg", .5, None, "அது என்ன ரகசியம்?!"),
 ("s01", "சிதம்பரம். பாகம் இரண்டு.", "Chidambaram. Part two.", A+"cd_gopuram.jpg", .5, None, None),
 ("s02", "அந்தத் திரைக்கு, இரண்டு நிறங்கள்.", "That curtain has two colours.", A+"cd_priest_lamp.jpg", .45, None, None),
 ("s03", "வெளியே கருப்பு. உள்ளே சிவப்பு.", "Black outside. Red inside.", A+"cd_curtain.jpg", .3, "கோயில் மரபு", None),
 ("s04", "ஏன்? அதற்கு ஒரு பொருள் உண்டு.", "Why? There is a meaning.", B+"tevaram_singers.jpg", .5, None, None),
 ("s05", "இங்கே இறைவன், மூன்று நிலைகளில் வழிபடப்படுகிறார்.", "Here, God is worshipped in three forms.", B+"muyalakan.jpg", .5, "கோயில் மரபு", None),
 ("s06", "மூன்றாவது நிலை… ஒன்றுமே இல்லை.", "The third form… is nothing at all.", A+"cd_empty_space.jpg", .5, None, None),
 ("s07", "இப்போது ஒரு வைரல் செய்தி. நடராஜரின் கால் விரல், காந்த மையத்தில் இருக்கிறதாம்!", "Now a viral claim: Nataraja's toe sits at the magnetic centre!", B+"compass_myth.jpg", .45, "வைரல் செய்தி", None),
 ("s08", "உண்மையா? வதந்தியா?", "Fact, or rumour?", A+"cd_vilva_gold.jpg", .5, None, None),
 ("s09", "இன்னொரு ஆச்சரியம். சுவிட்சர்லாந்து அறிவியல் ஆய்வகத்தில், ஒரு நடராஜர் சிலை!", "Another surprise: a Nataraja statue in a Swiss science laboratory!", A+"cd_akasha.jpg", .5, None, None),
 ("s10", "அங்கே, ஏன்?", "Why there?", A+"cd_golden_roof.jpg", .5, None, None),
 ("s11", "இவை எல்லாவற்றுக்கும் பின்னால்… அது என்ன ரகசியம்?", "Behind all of this… what is the secret?", B+"gopuram_karanas.jpg", .5, None, "அது என்ன ரகசியம்?"),
 ("s12", "உங்களுக்குத் தெரிந்த சிதம்பர ரகசியம் என்ன? கமெண்ட்டில் சொல்லுங்கள்.", "What Chidambaram secret do you know? Tell us in the comments.", A+"cd_devotees.jpg", .5, None, None),
 ("s13", "விடை, முழு வீடியோவில். அந்த வீடியோவை, இந்த வீடியோவுக்குக் கீழே லிங்க் செய்திருக்கிறோம். இப்போதே தொட்டுப் பாருங்கள்.", "The answer is in the full video, linked just below this Short. Tap it now.", A+"cd_breath.jpg", .5, None, "முழு வீடியோ, கீழே லிங்க்!"),
]
cues = []
for i, t, e, img, bx, tag, card in S:
    c = {"id": i, "text": t, "en": e, "pause_after": 0.1}
    if card:
        c["visual"] = {"kind": "quote", "bg": img, "motion": "still", "scale": 1.3 if i != "s00" else 1.0, "bias_x": bx}
        c["quote"] = {"text": card}
    else:
        c["visual"] = {"kind": "bg", "src": img, "darken": 0.04, "fill": True, "bias_x": bx}
        if tag: c["tag"] = tag
    cues.append(c)
cues.append({"id": "s14", "text": OUTRO, "en": "For more temple histories, fascinating facts and truths… subscribe to our channel! Every temple has a story.",
  "visual": {"kind": "quote", "bg": A+"cd_gopuram.jpg", "motion": "still", "scale": 0.9, "label": "SUBSCRIBE"},
  "quote": {"text": OUTRO}, "pause_after": 1.5})
brief = {
 "slug": "chidambaram-rahasyam-2-short",
 "title": "அது என்ன ரகசியம்?! 😮 சிதம்பரம் பாகம் 2 | Chidambaram Secret Part 2 #Shorts",
 "description": "", "format": "short", "music": "none", "music_credit": "No music bed (voice only).",
 "source": "Chidambaram Nataraja temple traditions (curtain colours, three forms of worship); magnetic-equator claim and CERN Nataraja statue explained in the full video. Traditions labelled on screen.",
 "tags": ["சிதம்பரம்", "சிதம்பர ரகசியம்", "நடராஜர்", "Chidambaram", "Chidambara Rahasyam", "Nataraja temple", "Shorts"],
 "photo_credits": ["AI-generated images (Google Flow)."],
 "thumbnail": {"image": A+"cd_nataraja.jpg", "text": "அது என்ன ரகசியம்?!", "kicker": "சிதம்பரம் பாகம் 2", "bias_x": 0.5, "bias_y": 0.3},
 "cues": cues}
json.dump(brief, open("briefs/chidambaram-rahasyam-2-short.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(len(cues), "cues,", sum(len(c["text"].split()) for c in cues[:-1]), "words (excl. outro)")

