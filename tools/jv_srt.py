"""Tamil + English SRT for a Jambavan Short from the voice ledger (Kumar word timings; English split by character share inside each cue).
Usage: python tools/jv_srt.py jambavan-part1"""
import json, sys, textwrap
slug = sys.argv[1]; D = f"output/Ascention/{slug}"
EN = {"jambavan-part1": [
 "A sea of a hundred yojanas. And nobody can cross it?!",
 "The vanara army that came searching for Sita stood before the ocean, heads bowed.",
 "But one of them sat quietly on a rock. Hanuman.",
 "An old bear walked slowly toward him. Jambavan.",
 "\"Maruti, why this silence? You are no ordinary vanara.\"",
 "\"As a child, you thought the rising sun was a fruit, and leapt into the sky.\"",
 "Tradition says: because of a curse from the sages, your own strength was forgotten.",
 "\"Remember today! You are the son of the wind. The speed of the wind is yours.\"",
 "\"Rise, Hanuman! For Rama's work, no one but you is fit.\"",
 "Hanuman's eyes slowly, slowly turned red. He rose.",
 "With the cry \"Jai Sri Ram!\", he climbed Mahendra mountain.",
 "But the secret that Hanuman himself had forgotten, how did this old one know it?",
 "The answer, in the next part.",
 "To learn more temple histories, interesting facts and truths, subscribe to our channel! Every temple is a story."],
 "jambavan-part2": [
 "Hanuman grew. Mountain-high, sky-high! Then he leapt into the sky and vanished. Left alone on the shore: Jambavan?!",
 "Who is he? Tradition says he was born from Brahma's yawn.",
 "Chiranjivi, immortal. One who saw many yugas with his own eyes.",
 "To humble the pride of Mahabali, Vishnu came as the small Vamana and asked for three steps of land.",
 "Then he grew. With one step he measured the earth, with another the sky.",
 "Jambavan saw that Trivikrama form with his own eyes.",
 "Tradition says he himself tells it in the Ramayana: I circled that Lord twenty-one times.",
 "For one who had seen so many yugas, what is surprising in knowing Hanuman's birth, his strength and his curse?",
 "That is why he waited until the time came.",
 "On the day of crossing the sea, with one word, he woke Hanuman.",
 "But the story does not end here.",
 "In another yuga, tradition says this same Jambavan fought Krishna for twenty-eight days.",
 "Krishna smiled. Why? That is another story.",
 "To learn more temple histories, interesting facts and truths, subscribe to our channel! Every temple is a story."]}[slug]
L = json.load(open(f"{D}/voice/timing_ledger.json", encoding="utf-8"))["cues"]
assert len(L) == len(EN), (len(L), len(EN))
def ts(t):
    t = max(0, t); h, r = divmod(t, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"
def chunks_ta(c, maxw=5):
    w = c["word_timings"]; out = []
    n = -(-len(w) // maxw); size = -(-len(w) // n)    # balanced chunks, no 1-word tails
    for i in range(0, len(w), size):
        g = w[i:i + size]
        out.append((g[0]["offset_s"], g[-1]["offset_s"] + g[-1]["duration_s"], " ".join(x["text"] for x in g)))
    return out
def chunks_en(c, text, maxc=34):
    lines = textwrap.wrap(text, maxc) or [text]; a, b = c["speech_start_s"], c["speech_end_s"]
    tot = sum(len(x) for x in lines); out = []; t = a
    for x in lines:
        d = (b - a) * len(x) / tot; out.append((t, t + d, x)); t += d
    return out
def write(path, items):
    items = [list(i) for i in items]
    for k in range(len(items) - 1):
        items[k][1] = min(items[k + 1][0] - 0.02, items[k][1] + 0.25) if items[k][1] < items[k + 1][0] else items[k + 1][0] - 0.02
    open(path, "w", encoding="utf-8").write("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(items, 1)))
    print(path, len(items), "captions")
write(f"{D}/{slug}.ta.srt", [x for c in L for x in chunks_ta(c)])
write(f"{D}/{slug}.en.srt", [x for c, e in zip(L, EN) for x in chunks_en(c, e)])
