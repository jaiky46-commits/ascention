"""Uppiliappan: English narration, line-for-line with briefs/uppiliappan.json (same cue ids), for the
English dub track (YouTube multi-language audio) and the English .srt.

    .venv\\Scripts\\python tools\\up_english.py
writes briefs/uppiliappan-english.json and adds `en` to briefs/uppiliappan.json's cues. Then:
    tools\\dub_track.py uppiliappan uppiliappan-english config_doc.json config_doc_en.json en
"""
import json

# characters keep Prabhat (the only male en-IN voice) but get their own pace and pitch,
# mirroring the Tamil cast: Markandeya warmer and higher, the old man slow and deep
MARKANDEYA = {"voice": "en-IN-PrabhatNeural", "rate": "-4%", "pitch": "+5Hz"}
OLD_MAN = {"voice": "en-IN-PrabhatNeural", "rate": "-18%", "pitch": "-16Hz"}
TA_VOICE = {"ta-MY-SuryaNeural": MARKANDEYA, "ta-IN-ValluvarNeural": OLD_MAN}

EN = {
    "l001": "A Perumal temple…",
    "l002": "Every day, the sacred offering is prepared here.",
    "l003": "Rice… kuzhambu… vegetables… sweets…",
    "l004": "But…",
    "l005": "One thing is missing.",
    "l006": "Salt!",
    "l007": "For generations, the offering made to the Lord of this temple… has been made without salt!",
    "l008": "But that is not the only surprise.",
    "l009": "Here, the Goddess who is with Perumal… has no separate sanctum of her own.",
    "l010": "She and the Lord… share the same sanctum!",
    "l011": "Why?",
    "l012": "Both these mysteries… are linked to one single story.",
    "l013": "A sage… a little girl… an old man… and… a wedding!",
    "l014": "But that old man… who was he really?",
    "l015": "Uppiliappan Temple. The Lord without salt… why?",
    "l016": "Near Kumbakonam lies… Thiruvinnagar.",
    "l017": "Today devotees call it the Uppiliappan temple, and it is revered as one of the hundred and eight Vaishnava Divya Desams.",
    "l018": "But to understand this temple… we must go beyond its stones, and into its story.",
    "l019": "Because every strange tradition here… has a story behind it.",
    "l020": "And at the heart of that story… is the sage Markandeya.",
    "l021": "Long, long ago… the sage Markandeya was performing intense penance to the Lord.",
    "l022": "What was his wish?",
    "l023": "That Mahalakshmi herself… would be born as his daughter.",
    "l024": "And that he could give that daughter… in marriage to Narayana himself.",
    "l025": "One day… in the middle of that penance… a miracle.",
    "l026": "Beneath a tulasi plant… a tiny baby girl!",
    "l027": "The sage lifted the child into his arms. He knew at once that she was no ordinary child.",
    "l028": "He named her Bhoomidevi, and raised her as his very own daughter.",
    "l029": "Days passed. Years passed.",
    "l030": "The child grew up… and reached the age of marriage.",
    "l031": "But the sage's wish never changed. In his heart there was only one thought…",
    "l032": "The one who marries my daughter… must be Narayana.",
    "l033": "But… one day… at the door of Markandeya's ashram… an old man arrived.",
    "l034": "A staff in his hand. A slow walk. An aged face.",
    "l035": "But… in his eyes… there was something mysterious.",
    "l036": "He looked at the sage.",
    "l037": "O sage… I wish to marry your daughter.",
    "l038": "Markandeya was shaken.",
    "l039": "What? My daughter? She is still so young!",
    "l040": "The old man stood there calmly. The sage went on…",
    "l041": "She knows nothing of family life. She cannot even cook properly!",
    "l042": "She doesn't even know how much salt to put in the food!",
    "l043": "The old man… smiled a little.",
    "l044": "Is that so? Even if she cooks without salt… I will eat it, and find it delicious.",
    "l045": "Markandeya could not understand.",
    "l046": "Who was this old man? And why was he so determined… to marry his daughter?",
    "l047": "The sage tried to send him away. But… the old man would not leave.",
    "l048": "At last… Markandeya closed his eyes. In his heart, only one name…",
    "l049": "Narayana…",
    "l050": "He opened his eyes. But… the old man was gone.",
    "l051": "There stood… the conch! The discus! Lakshmi! And… in his radiant divine form… Sriman Narayana!",
    "l052": "Markandeya understood everything.",
    "l053": "The son-in-law he had prayed for… had come to his own door… as an old man!",
    "l054": "Markandeya was overjoyed. His prayer had been answered.",
    "l055": "Bhoomidevi… married the Lord.",
    "l056": "After the wedding, the Lord chose to stay right here.",
    "l057": "That is why, even today, Bhoomidevi Thayar stands together with the Lord in this sacred shrine.",
    "l058": "Not in a separate sanctum. In the same sanctum.",
    "l059": "A wedding story… has become a temple tradition.",
    "l060": "But… the most delicious part of this story is still to come.",
    "l061": "One thing Markandeya said to the old man…",
    "l062": "My daughter doesn't even know how to add salt properly.",
    "l063": "And the old man replied…",
    "l064": "Even if she cooks without salt… I will eat it.",
    "l065": "Once he was revealed to be the Lord… those words became a tradition.",
    "l066": "Temple tradition says that, even today at Uppiliappan, no salt is added to the offerings made to the Lord.",
    "l067": "This is… Uppiliappan!",
    "l068": "The name is explained both as Uppu-illa Appan, the Lord without salt… and as Oppilla Appan, the Lord without equal.",
    "l069": "But here's a small science question… can food taste good without salt?",
    "l070": "Salt is not the only taste our tongue can sense.",
    "l071": "Sweet… sour… bitter… umami…",
    "l072": "And the aroma of spices, the fragrance of roasting, the texture of food… all of these together make us feel that food is tasty.",
    "l073": "So food without salt does not mean food without taste.",
    "l074": "But what matters here is not the science.",
    "l075": "It is that an old promise… is still alive today as a kitchen tradition.",
    "l076": "Now… another question.",
    "l077": "In many Vaishnava temples, the Lord has one shrine, and the Goddess has a separate shrine.",
    "l078": "But here? Bhoomidevi Thayar… is in the same sanctum as the Lord.",
    "l079": "Why? The temple's tradition answers… with that wedding story.",
    "l080": "Because Bhoomidevi is enshrined here as the Lord's own consort, she is not kept apart. We see her together with him.",
    "l081": "See how a legend lives on… even in the very layout of a temple.",
    "l082": "But… when you visit Uppiliappan, you will notice another living being. The temple elephant.",
    "l083": "A huge body. Big ears. Eyes that win your heart at first sight.",
    "l084": "But… have you noticed how it sometimes sways back and forth?",
    "l085": "What is that? Devotion? Habit? Or… is there science behind it?",
    "l086": "Elephants are highly intelligent, social animals.",
    "l087": "In some elephants kept in captivity, studies have recorded repetitive behaviour, such as swaying back and forth.",
    "l088": "Many factors, like their surroundings, how much they can move, social contact and daily routine, can affect an elephant's behaviour.",
    "l089": "But why one particular elephant sways at one particular moment… no one can say for sure from a video alone.",
    "l090": "So… let us see faith as faith, and science as science.",
    "l091": "Trying to understand both… that is true curiosity.",
    "l092": "We entered this temple with one question. Why is there no salt here?",
    "l093": "But… behind that question…",
    "l094": "there was a sage's penance. There was a child's story. There was an old man. There was a wedding. There was a promise.",
    "l095": "That promise… still lives on today as a kitchen tradition.",
    "l096": "And because of the same story, temple tradition says Bhoomidevi Thayar stays with the Lord in the same sanctum.",
    "l097": "A temple is not just stone. Not just a tower. Not just an idol.",
    "l098": "It is a place where the story one generation told… the next generation lives.",
    "l099": "That is why, at Uppiliappan, the promise behind the saltless offering… is greater than the offering itself.",
    "l100": "The next time you visit the Uppiliappan temple, just think about one question.",
    "l101": "If that old man had never come to the door that day… would there be salt in this temple today?",
    "l102": "For more temple histories, fascinating facts and truths… subscribe to our channel! Every temple has a story.",
}


def main():
    ta = json.load(open("briefs/uppiliappan.json", encoding="utf-8"))
    ids = [c["id"] for c in ta["cues"]]
    assert ids == list(EN), "cue ids differ from briefs/uppiliappan.json"
    cues = []
    for c in ta["cues"]:
        c["en"] = EN[c["id"]]
        e = {"id": c["id"], "text": EN[c["id"]], "pause_after": c.get("pause_after", 0)}
        e.update(TA_VOICE.get(c.get("voice"), {}))
        cues.append(e)
    json.dump(ta, open("briefs/uppiliappan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    en = {"slug": "uppiliappan-english", "title": "Uppiliappan: the Lord without salt (English narration)",
          "description": "", "music": "none", "cues": cues}
    json.dump(en, open("briefs/uppiliappan-english.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(len(cues), "English cues;", sum(1 for c in cues if "voice" in c), "character lines")


if __name__ == "__main__":
    main()
