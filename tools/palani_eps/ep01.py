# HyperFrames inserts for Palani Part 1 (D:/Claude Project/Ascension/palani-part1). Keys = first words of the narration line (cue).
# All times are seconds on the insert's own clock; "dur" is the clip length used by tools/palani_hf.py (standalone, voice not final yet).
# "cues_span" = how many consecutive narration lines the insert should cover when it is laid over the real timing.
HF = {
    "ஒரு சிலை. ஒன்பது நச்சுப்": ("hf_p1_hook", "palani_hook", {"dur": 7.5, "cues_span": 2, "eq": "ஒன்பது நச்சு = ஒரு மருந்து?!", "tag": "நம்பிக்கை", "title": "நச்சு எப்படி மருந்தாகும்?"}),
    "தமிழ்நாட்டின் திண்டுக்கல்": ("hf_p1_map", "palani_map", {"dur": 8.0, "cues_span": 3, "tag": "வரைபடம் அல்ல — விளக்கப் படம்"}),
    "ஐயாயிரம் ஆண்டுகள். இருநூறு": ("hf_p1_bogar", "palani_bogar", {"dur": 8.0, "cues_span": 4, "tag": "மரபு / ஆய்வாளர் கருத்து",
        "cards": [("ஐயாயிரம் ஆண்டுகளுக்கு முன்", "", "ஒரு மரபு"), ("கி.பி. 211", "கதிர்காமத்தில்", "இன்னொரு மரபு"),
                  ("பதினாறாம் நூற்றாண்டு", "வேறு ஒரு காலம்", "ஒரு ஆராய்ச்சியாளர்")]}),
    "ஒன்பது நச்சுப் பொருட்களை": ("hf_p1_nine", "palani_nine", {"dur": 7.0, "cues_span": 1, "tag": "மரபு: சித்த மருத்துவம்"}),
    "நாற்பத்தெட்டு நாட்கள் விரதம்": ("hf_p1_kavadi", "palani_kavadi", {"dur": 8.0, "cues_span": 6, "tag": "இன்றும் தொடரும் வழக்கம்"}),
    "இரண்டாயிரத்து மூன்றில் கயிற்றுக்": ("hf_p1_ways", "palani_ways", {"dur": 7.5, "cues_span": 2,
        "ways": ["கல் படிகள்", "சாய்வுப் பாதை", "இழுவை ரயில்", "கயிற்றுக் கார்"], "sub": "கயிற்றுக் கார் · ஒரு மணி நேரத்துக்கு",
        "rows": [("2003", 250), ("2018", 1500)], "unit": "பேர்"}),
    "விழா பூசை, அதிகாலையில்": ("hf_p1_pujas", "palani_sunclock", {"dur": 8.0, "cues_span": 2,
        "labels": [("விழா பூசை", "அதிகாலை"), ("உச்சிக்காலப் பூசை", "நண்பகல்"), ("சாயரட்சைப் பூசை", "மாலை"), ("ராக்காலப் பூசை", "இரவு")]}),
    "வாழைப்பழம், வெல்லம், நெய்,": ("hf_p1_pancha", "palani_pancha", {"dur": 8.0, "cues_span": 2,
        "ingredients": ["வாழைப்பழம்", "வெல்லம்", "நெய்", "தேன்", "ஏலக்காய்"], "year": "2019"}),
    "இதுவரை சொன்னது கதை.": ("hf_p1_belief_record", "palani_split", {"dur": 6.5, "cues_span": 1,
        "left": ("நம்பிக்கை", ["ஞானப்பழக் கதை", "இடும்பன் கதை"]), "right": ("பதிவு", ["திருமுருகாற்றுப்படை", "சங்க இலக்கியம்"]),
        "foot": "இதுவரை கதை. இப்போது பதிவு."}),
    "இரண்டாயிரத்து நான்கு, ஜனவரி.": ("hf_p1_cliff", "palani_cliff", {"dur": 8.0, "cues_span": 3}),
}
