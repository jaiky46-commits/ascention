"""One-off setup for Pinnani Ep 2 (Nokia): Flow prompts, visual plan, HyperFrames graphics plan."""
import json
import os

EP = r"D:\Claude Project\Pinnani\ep02-nokia"
LOCK = ("cinematic documentary still, photorealistic, 35mm film look, moody low-key lighting with warm practical "
        "light sources, teal-and-amber colour grade, subtle film grain, shallow depth of field, 16:9, no text, "
        "no letters, no logos, no brand names, no watermark")
THUMB = ("hyper-realistic, vivid saturated colours, dramatic orange sunset sky with blue clouds, high contrast, sharp detail, "
         "16:9 YouTube thumbnail composition, no text, no letters, no logos, no watermark")
PH = "a small plain candy-bar mobile phone with a monochrome screen and a number keypad, no logo, no text on the casing"
P = [
    ("T1", "thumbnail", "Left side: a young South Indian woman factory worker in a blue work smock and cap, one tear on her cheek, holding " + PH + " in her hand. Behind her: a huge dark phone-assembly factory with a heavy chained steel gate and a padlock, under a stormy orange sunset. Generic person, not a real individual. Keep the top-right third of the frame clear for text.", THUMB),
    ("N01", "hook", "Aerial view at dawn of a vast modern electronics factory complex with long blue-roofed buildings in South India, buses arriving, morning mist, no signage."),
    ("N02", "hook", "Women in plain blue work smocks and caps walking in through a factory gate at dawn, seen from behind, company buses parked behind them, warm sun flare. Generic people."),
    ("N03", "hook", "Close-up of gloved hands placing a tiny component into " + PH + " on an assembly line, shallow depth of field."),
    ("N04", "hook", "A factory notice board at dusk with a single blank sheet of paper pinned to it (no text), workers' silhouettes standing quietly reading it, heavy mood."),
    ("N05", "ch1", "A small Indian shop in the 2000s with a glass counter displaying rows of simple candy-bar mobile phones with no logos, a shopkeeper behind it, warm bulbs."),
    ("N06", "ch1", "A hand holding " + PH + " at a roadside tea stall, blurred Indian street behind, evening light."),
    ("N07", "ch1", "A long row of Indian people at a bus stand each talking on a mobile phone, seen from behind, evening golden light."),
    ("N08", "ch2", "A long polished table with a folder, a pen and a brass lamp, hands of two officials signing documents, officials seen from behind, no faces, formal Tamil Nadu government office mood."),
    ("N09", "ch2", "Construction cranes and steel frames of a huge factory rising in dusty fields near Chennai in 2005, golden hour, workers tiny in the scene."),
    ("N10", "ch2", "A lorry being loaded with plain cardboard cartons of mobile phones at a factory dock at night, floodlights, no markings or text."),
    ("N11", "ch2", "Interior of a huge electronics factory with long assembly lines and women in blue smocks and caps working, seen from a high gallery, bright but moody light."),
    ("N12", "ch2", "A giant warehouse with stacks of plain unlabelled phone boxes rising to the ceiling, a forklift driving between them, no text."),
    ("N13", "ch2", "Stacked shipping containers at Chennai port at sunrise with a cargo ship behind, no logos, no readable text."),
    ("N14", "ch2b", "Young women in the early morning waiting at a roadside for company buses, bags in hand, a South Indian village behind them, dawn light. Generic people seen from behind."),
    ("N15", "ch2b", "Macro shot of fine tweezers holding a tiny electronic component above a green circuit board, steady fingers, warm light."),
    ("N16", "ch2b", "A group of factory workers sitting peacefully on the ground outside a factory gate in a quiet strike, seen from behind, no banners, no text."),
    ("N17", "ch3", "A glass touchscreen smartphone glowing on a dark pedestal under a single spotlight, plain front, no logo, reflections on black glass."),
    ("N18", "ch3", "An old candy-bar mobile phone on the left and a glass touchscreen smartphone on the right on a dark wooden table, dramatic side light, no logos."),
    ("N19", "ch3", "A snowy Nordic city office building at dusk with lit windows and a frozen street, Finnish winter mood, no signs."),
    ("N20", "ch3", "A burning oil platform at night in a dark stormy sea, flames lighting the waves, no people, dramatic metaphor of a burning platform."),
    ("N21", "ch3", "A crowded Indian electronics market street full of small shops selling cheap dual-SIM phones, colourful, evening bustle, no readable signs."),
    ("N22", "ch4", "A glass boardroom high above a city at dusk, two silhouetted figures shaking hands at the far end of a long table with a document, no faces."),
    ("N23", "ch4", "A factory floor where all the conveyor belts are stopped, a single yellow warning light, dust in the air, no workers."),
    ("N24", "ch5", "An Indian government tax office with towers of files tied in red cloth, a ceiling fan, a clerk's hand stamping a paper, dusty shafts of light."),
    ("N25", "ch5", "An Indian high court building exterior, red colonial architecture and wide steps, early morning mist, no people, no signs."),
    ("N26", "ch5", "A heavy brass padlock and chain locking a tall steel factory gate at dusk, a dark factory behind it."),
    ("N27", "ch5", "A desk under a lamp with a calculator, a ledger with red ink lines and a stack of blank documents, dim office, magnifying glass on the pages."),
    ("N28", "ch6", "Women in blue smocks walking out of a factory gate in the evening carrying their bags, quiet and subdued, seen from behind. Generic people."),
    ("N29", "ch6", "A long empty assembly line covered with dust sheets and a single wall clock stopped, afternoon light through high windows."),
    ("N30", "ch6", "A modest hostel room with a packed suitcase on a narrow bed and a window with evening light, nobody visible."),
    ("N31", "ch6", "A woman's hands stringing jasmine flowers into a garland on a house veranda step, soft morning light, no face visible."),
    ("N32", "ch6", "A modern electronics factory in a green mountain valley in Southeast Asia, trucks arriving, new buildings, clear morning, no signs."),
    ("N33", "ch7", "An antique brass balance scale on a dark table with three heavy weights of different sizes, dim room, dust in a beam of light."),
    ("N34", "ch7", "Three closed folders on a detective's desk beside a lamp and a magnifying glass, dark moody noir lighting, no text on the folders."),
    ("N35", "ch8", "A vast empty abandoned factory hall with shafts of light and floating dust, one old chair, quiet."),
    ("N36", "ch8", "Women in clean white smocks and caps packing small plain white power adapters on a bright production line, no logos, seen from behind."),
    ("N37", "ch8", "Aerial view at golden hour of a modern industrial zone in South India with many factory buildings, trucks and coconut palms, no signs."),
    ("N38", "ch8", "A clean smartphone assembly line with glass-front phones moving on a belt, workers in white coats seen from behind, cool light, no logos."),
]
out = ["# Ep 2 · Nokia's Chennai factory — Flow image prompts", "",
       "Make each image in Flow (16:9) and save the best as",
       r"`D:\Claude Project\Pinnani\ep02-nokia\flow\<code>.png` (N01.png … N38.png, and T1.png). Names like `N07.png_2K_….jpg` are fine too.",
       "No real people's faces, no logos, no brand names, no readable text. If Flow adds any, regenerate.",
       "T1 uses a brighter thumbnail style; everything else uses the Pinnani documentary look. The phones in the prompts are described by shape only.", ""]
for item in P:
    code, ch, p = item[0], item[1], item[2]
    style = item[3] if len(item) > 3 else LOCK
    out += [f"## {code} · {ch}", "```", f"{p} {style}", "```", ""]
os.makedirs(EP + r"\flow", exist_ok=True)
open(EP + r"\flow_prompts.md", "w", encoding="utf-8").write("\n".join(out))

plan = {"_note": "Images per chapter in order. Chapter paragraphs are split across them by time.",
        "hook": ["N01", "N02", "N03", "N04"], "ch1": ["N05", "N06", "N07"],
        "ch2": ["N08", "N09", "N10", "N11", "N12", "N13"], "ch2b": ["N14", "N15", "N16"],
        "ch3": ["N17", "N18", "N19", "N20", "N21"], "ch4": ["N22", "N23"],
        "ch5": ["N24", "N25", "N26", "N27"], "ch6": ["N28", "N29", "N30", "N31", "N32"],
        "ch7": ["N33", "N34"], "ch8": ["N35", "N36", "N37", "N38"],
        "lessons": ["N14", "N28", "N37"], "close": ["N06"]}
json.dump(plan, open(EP + r"\visual_plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def big(title, n, at, label, sub="", sub_at=None, span=1.5):
    d = {"title": title, "n": n, "at": at, "span": span, "label": label, "sub": sub}
    if sub_at is not None:
        d["sub_at"] = sub_at
    return ["bignum", d]


def bars(title, unit, rows):
    return ["bars", {"title": title, "unit": unit, "rows": rows}]


H = [
    ("ஒரு காலத்துல எட்டாயிரத்துக்கும்", "jobs8000", big("நேரடி வேலை", 8000, 0, "பேர்", "செய்திகள் படி: 25,000 பேர் – மறைமுகம்", 1, 1.6)),
    ("இரண்டாயிரத்து ஏழு. அந்த வருஷத்தோட கடைசி மூணு மாசத்துல", "peak40", big("Nokia – உச்சம் (2007)", 40, 1, "% – உலக போன் சந்தை", "ஸ்மார்ட்போன்ல பாதிக்கு மேல", 3)),
    ("வளர்ச்சி வேகம் பயங்கரம்", "sixcrore", big("ஸ்ரீபெரும்புதூர்", 60000000, 1, "போன்கள் – வெறும் 20 மாசத்துல", "அக்டோபர் 2008-க்குள்: 20 கோடிக்கும் மேல", 2, 2.0)),
    ("இரண்டாயிரத்து எட்டுல கிட்டத்தட்ட எழுபது சதவீதம்", "indiashare", bars("இந்தியாவில் Nokia பங்கு (%)", "%", [["2008", 70, 0], ["2009 கடைசி", 54, 1], ["ஜூன் 2010", 36, 2]])),
    ("அந்த வருஷத்தோட முதல் மூணு மாசத்துல, Samsung", "samsung", bars("2012 முதல் காலாண்டு – விற்ற போன்கள்", "மில்லியன்", [["Samsung", 93.5, 0], ["Nokia", 82.7, 1]])),
    ("இரண்டாயிரத்து பதினைந்து, ஜூலை.", "writeoff", bars("Microsoft – Nokia ஒப்பந்தம்", "பில்லியன் டாலர்", [["கொடுத்த விலை", 7.2, 3], ["எழுதித் தள்ளிய இழப்பு", 7.6, 4]])),
    ("வருமான வரித்துறை கோரிக்கை பல மடங்கு வளர்ந்துச்சு", "taxgrow", bars("வருமான வரி கோரிக்கை (கோடி ரூபாய்)", "கோடி", [["2013 – தொடக்கம்", 2000, 0], ["வட்டி, அபராதத்தோட", 15258, 1]])),
    ("இரண்டாயிரத்து பதினாலு ஆரம்பம்.", "tn2400", big("தமிழ்நாடு வணிக வரி நோட்டீஸ்", 2400, 2, "கோடி ரூபாய்", "ஏற்றுமதி வரி விலக்கு – 2009 முதல் 2011", 3)),
    ("இரண்டாயிரத்து பதினாலு, ஏப்ரல் பத்தாம் தேதி", "vrs5000", big("தன்னார்வ ஓய்வு திட்டம்", 5000, 1, "பேர் ஏத்துக்கிட்டாங்க", "ஒரு தொழிலாளிக்கு சுமார் ₹5.5 லட்சம் (ஒரு செய்தி)", 2)),
    ("அந்த ஆண்டு ஆகஸ்ட் வாக்குல", "output15to2", bars("மாசத்துக்கு தயாரான போன்கள்", "மில்லியன்", [["உச்சத்துல", 15, 0], ["ஆகஸ்ட் 2014", 2, 1]])),
    ("இரண்டாயிரத்து பத்தொன்பது, நவம்பர்.", "salcomp215", big("Salcomp வாங்கிய விலை", 215, 2, "கோடி ரூபாய் (செய்திகள்)", "மொபைல் சார்ஜர்கள் தயாரிக்கும் கம்பெனி", 3, 1.4)),
    ("சில செய்தி அறிக்கைகள் படி, இப்போ அங்க எட்டாயிரம்", "women85", big("இன்றைய தொழிற்சாலை", 85, 1, "% பெண்கள்", "சுமார் 8,000 பேர் · Apple பாகங்கள் 60% வரை", 2, 1.4)),
    ("இன்னொரு பக்கமும் இருக்கு.", "tnexports", bars("தமிழ்நாடு மின்னணு ஏற்றுமதி", "பில்லியன் டாலர்", [["2023–24", 9.56, 2], ["2024–25", 14.65, 3]])),
]
hf = {"_note": "HyperFrames graphics. Key = start of the paragraph's text; value = [name, template, params]."}
for key, name, (tpl, params) in H:
    hf[key] = [name, tpl, params]
json.dump(hf, open(EP + r"\hf_inserts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# the brief builder matches an insert by the paragraph's whole text, not only its first sentence
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pinnani_brief.py")
s = open(p, encoding="utf-8").read()
old = 'name = next((v[0] for k, v in hf.items() if paras[p][0]["text"].startswith(k)), None)'
if old in s:
    s = s.replace(old, 'ptext = " ".join(x["text"] for x in paras[p])\n                name = next((v[0] for k, v in hf.items() if ptext.startswith(k)), None)')
    open(p, "w", encoding="utf-8").write(s)
print(len(P) - 1, "prompts + thumbnail;", len(H), "graphics")
