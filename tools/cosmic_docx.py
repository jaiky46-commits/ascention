"""Build the Unsolved Universe upload pack (Word) + English .srt captions for every finished episode.
    .venv\\Scripts\\python tools\\cosmic_docx.py
"""
import json, os, re
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = f"{ROOT}/output/new-explainer-channel/cosmic-history"
TH = f"{ROOT}/output/new-explainer-channel/thumbnails"


def ts(t): t = int(t); return f"{t // 60}:{t % 60:02d}"


def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(epdir, out):
    words = json.load(open(f"{epdir}/words.json")); chunks, cur = [], []
    for w in words:
        if cur and (w["line"] != cur[-1]["line"] or w["offset_s"] - (cur[-1]["offset_s"] + cur[-1]["duration_s"]) > 0.28 or len(cur) >= 7):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur: chunks.append(cur)
    with open(out, "w", encoding="utf-8") as fh:
        for i, c in enumerate(chunks, 1):
            a = c[0]["offset_s"]; b = c[-1]["offset_s"] + c[-1]["duration_s"] + 0.2
            if i < len(chunks): b = min(b, chunks[i][0]["offset_s"])
            fh.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{' '.join(w['text'] for w in c)}\n\n")


EPS = [
 dict(
  key="ep01", dir="ep01-the-997-problem", file="ep01_trial_v2.mp4", thumb="ep01_thumbnail.jpg", number=1,
  titles=["Did We Just Find Alien Life? The 99.7% Claim on Trial",
          "The 99.7% Alien Claim: Is It a Mistake?",
          "Scientists Are 99.7% Sure About Alien Life... Here Is Why Nobody Believes It",
          "K2-18b: The Alien Life Claim That Fell Apart (Or Did It?)",
          "The Trial of K2-18b: Alien Life or a Statistical Mirage?"],
  thumb_text="ALIEN LIFE... OR A MISTAKE?   (badge: 99.7% SURE)",
  thumb_note="Teal ocean world K2-18b glowing on the right, a giant red rubber stamp slamming down on it. Left: three stacked lines in white / amber / red. Never reveals the answer.",
  chapters=[(0, "The announcement"), (8, "How do you put a planet on trial?"), (22, "Meet the suspect: K2-18b"), (31, "The case that already failed (Venus)"),
            (37, "The boy who cried wolf: why 5-sigma"), (42, "The evidence: dimethyl sulfide"), (52, "Cross-examination"),
            (58, "The twist: a comet"), (66, "The verdict"), (70, "Why a tree may be rarer than gold")],
  hook="In April 2025 astronomers announced a 99.7% sign of alien life on a planet 124 light-years away. So why do most scientists say we have not found it? This is the full case, the evidence, the cross-examination, and a twist from a comet that changes what the number means.",
  body=["The planet is K2-18b, a possible 'hycean' world: a deep ocean under a hydrogen atmosphere. The James Webb Space Telescope saw hints of dimethyl sulfide (DMS), a gas that on Earth is made almost only by marine life.",
        "The claim was 3-sigma (about 99.7%). Physics asks for 5-sigma, about a 1-in-3.5-million chance of a fluke, before it calls something a discovery. We explain the difference, with the story of the boy who cried wolf and the 2020 phosphine-on-Venus claim that did not hold up.",
        "Then the twist: DMS has also been found in comet 67P, a lifeless body visited by the Rosetta spacecraft. We finish with a strange comforting thought: an ordinary tree may be rarer in the universe than gold."],
  sources=["Madhusudhan et al. (2025), JWST observations of K2-18b: possible dimethyl sulfide / dimethyl disulfide (3-sigma).",
           "Independent re-analyses of the same data (2025): methane confirmed at about 4-sigma; no statistically significant dimethyl sulfide.",
           "Madhusudhan et al. (2021), the 'hycean world' proposal, Astrophysical Journal.",
           "Greaves et al. (2020), phosphine in the clouds of Venus, Nature Astronomy, and later re-analyses.",
           "'Evidence for Abiotic Dimethyl Sulfide in Cometary Matter' (2024), using ESA Rosetta data from comet 67P/Churyumov-Gerasimenko.",
           "Kepler mission and the transit method: NASA Ames."],
  tags=["alien life", "K2-18b", "James Webb Space Telescope", "JWST", "exoplanet", "biosignature", "dimethyl sulfide", "hycean world", "is there alien life", "life on other planets",
        "5 sigma", "three sigma", "Venus phosphine", "comet 67P", "Rosetta", "Kepler telescope", "transit method", "space explained", "astronomy explained", "science explained",
        "animated science", "Unsolved Universe", "what we don't know yet", "astrobiology", "habitable planets"],
  pinned="Honest question: if a result is 99.7% likely, would YOU believe it, or do you want 5-sigma like the physicists? And what would convince you that we are not alone?",
  credits=["NASA, ESA, CSA, STScI (Webb images), NASA/Ames (Kepler, exoplanet art), NASA/JPL-Caltech (TRAPPIST-1, Venus art), ESA/Rosetta (comet 67P), NASA/JPL Voyager, Mariner 10, Solar Dynamics Observatory, Suomi NPP."]),
 dict(
  key="ep02", dir="ep02-the-impossible-galaxies", file="ep02_galaxies.mp4", thumb="ep02_thumbnail.jpg", number=2,
  titles=["Did the James Webb Telescope Just Break the Big Bang?",
          "The Impossible Galaxies: Too Big, Too Early, Too Bright",
          "How Can a Galaxy Be Older Than the Universe Allows?",
          "Webb Found Galaxies That Should Not Exist. Here Is What That Really Means",
          "The Twist Nobody Told You About the 'Impossible' Webb Galaxies"],
  thumb_text="TOO OLD?   (badge: 290 MILLION YEARS OLD)",
  thumb_note="A huge glowing spiral galaxy sitting in a tiny baby crib, big white and amber text on the left. Question, no answer shown.",
  chapters=[(0, "July 2022: the headlines"), (8, "Every telescope is a time machine"), (16, "The recipe for building a galaxy"), (21, "Webb finds the impossible"),
            (32, "Did it break the Big Bang?"), (38, "The four suspects"), (47, "The great debate"), (50, "The black-hole twist"), (61, "The answer"), (66, "Where did the gold come from? (Next)")],
  hook="When the James Webb Space Telescope looked deeper than anyone had before, it found galaxies that seem too big, too bright and too early. Headlines said the Big Bang was broken. Was it? We follow the evidence, the four suspects, and a black-hole twist that most coverage skipped.",
  body=["We start with the idea that every telescope is a time machine, the age of the universe (13.8 billion years) and the oldest light there is. Then the recipe for how galaxies should grow, and why Webb's galaxies, seen only about 290 million years after the Big Bang, stress it.",
        "The honest answer: the Big Bang model was not broken. What is under stress is our recipe for how galaxies form. We meet four suspects: wrong mass measurements, unusual early stars, feedback-free starbursts, and new physics. Then the twist: little red dots and early black holes that may be faking the weight of whole galaxies.",
        "At the end we answer the question we open with, and set up the next episode: where the gold, iron and oxygen in your body actually came from."],
  sources=["Carniani et al. (2024), spectroscopic confirmation of JADES-GS-z14-0 at redshift 14.3 (about 290 million years after the Big Bang), Nature.",
           "ALMA detections of oxygen in JADES-GS-z14-0 (two independent studies, 2025).",
           "Dekel et al. (2023), 'Efficient formation of massive galaxies at cosmic dawn by feedback-free starbursts', MNRAS.",
           "Bogdan et al. (2023), Chandra + JWST detection of a black hole in UHZ1 at redshift 10.1 (about 470 million years after the Big Bang), Nature Astronomy.",
           "JWST 'little red dots' studies (2023-2025) interpreting many as black holes in dense gas cocoons.",
           "Planck / WMAP results on the cosmic microwave background and the age of the universe."],
  tags=["James Webb Space Telescope", "JWST", "impossible galaxies", "Big Bang", "did JWST break the Big Bang", "early universe", "cosmic dawn", "age of the universe",
        "little red dots", "black holes", "UHZ1", "JADES-GS-z14-0", "cosmology", "galaxy formation", "dark matter", "cosmic microwave background", "space explained",
        "astronomy explained", "science explained", "animated science", "Unsolved Universe", "what we don't know yet", "Webb telescope discoveries", "universe too old", "feedback free starbursts"],
  pinned="Which suspect do YOU think is most likely: wrong measurements, strange early stars, feedback-free starbursts, or new physics? And what would you want Webb to look at next?",
  credits=["NASA, ESA, CSA, STScI and ESA/Webb (CC BY 4.0) for Webb images; NASA/ESA Hubble; NASA/JPL-Caltech; ESA/Planck; NASA/CXC (Chandra); ESO; Event Horizon Telescope collaboration. Full per-image list in CREDITS.txt."]),
 dict(
  key="ep03", dir="ep03-the-planet-inside-you", file="ep03_planet.mp4", thumb="ep03_thumbnail.jpg", number=3,
  titles=["A Dead Planet May Be Hiding Inside the Earth",
          "Where Does Gold Really Come From? The Answer Is Still Unsolved",
          "The Gold in Your Ring Was Made by Dead Stars Colliding. That Is Not the Whole Story",
          "Is a Piece of Another Planet Buried Under Your Feet?",
          "We Watched Gold Being Made. Then Science Got Complicated"],
  thumb_text="A DEAD PLANET INSIDE EARTH?   (badge: IT WAS IN THE ROCKS)",
  thumb_note="Cut-away Earth with two glowing continent-sized blobs sitting on the core. Thumbnail art pending (needs Flow credits).",
  chapters=[(0, "August 17, 2017: the chirp"), (7, "You are made of star stuff"), (14, "The sixty-year mystery"), (21, "The night we saw gold being forged"),
            (28, "Is that the whole story? Magnetars"), (36, "From a dead star to the young Earth"), (45, "The planet inside you: Theia"), (53, "The gold twist"), (59, "The answer")],
  hook="In 2017 we watched two dead stars collide and forge gold for the first time. But where did the gold in YOUR ring really come from, and could a piece of another planet still be buried under your feet? Two stories, two open questions.",
  body=["We start with the elements: why stars cannot make anything heavier than iron, and the sixty-year hunt for where gold, platinum and uranium are made. Then the night of August 17, 2017, when gravitational waves and light from a neutron-star collision showed us a place where gold is forged.",
        "Then the honest part: collisions may not be the whole story. A 2025 study suggests giant flares from magnetars may make up to about 10% of the heavy elements. Then the Earth: the giant impact that made the Moon, the puzzle of why the Moon matches Earth so closely, and a 2023 proposal that two continent-sized blobs deep under Africa and the Pacific are the remains of the impactor, Theia.",
        "And the gold twist: most of Earth's gold sank into the core, so the gold in a ring probably arrived later on asteroids."],
  sources=["Abbott et al. (2017), GW170817: observation of gravitational waves from a binary neutron star inspiral (LIGO/Virgo), and the multi-messenger observations, Astrophysical Journal Letters.",
           "Kilonova AT2017gfo discovery and spectra (2017), including Drout et al. and Kasen et al., Science / Nature.",
           "Burbidge, Burbidge, Fowler and Hoyle (1957), Synthesis of the elements in stars (the r-process framework).",
           "Patel et al. (2025), r-process nucleosynthesis in the 2004 SGR 1806-20 giant flare (up to about 10% of Galactic r-process).",
           "Yuan, Desch et al. (2023), 'Moon-forming impactor as a source of Earth's basal mantle anomalies', Nature.",
           "Late veneer hypothesis for Earth's crustal gold (Willbold et al. 2011 and others)."],
  tags=["where does gold come from", "neutron star collision", "kilonova", "GW170817", "gravitational waves", "magnetar", "r-process", "Theia", "Moon formation", "giant impact hypothesis",
        "large low velocity provinces", "Earth's mantle", "LLVP", "Earth core gold", "late veneer", "origin of elements", "space explained", "astronomy explained", "science explained",
        "animated science", "Unsolved Universe", "what we don't know yet", "planet inside Earth", "how was the Moon made", "gold origin"],
  pinned="Which part surprised you most: gold made by colliding dead stars, magnetar flares, or a piece of another planet under our feet? And what should the next case be?",
  credits=["NASA, ESA, STScI, NASA/JPL-Caltech, NASA/Goddard, LIGO/Virgo/NSF, Apollo and LRO imagery (NASA). Full per-image list in CREDITS.txt."]),
]

DISCLOSURE = ("Altered or synthetic content: YES. Tick the box in YouTube Studio. The narration is an AI voice and the cartoon illustrations are AI-generated; real space photos are credited in the description. "
              "No real person is imitated.")
CHECKLIST = ["Upload the .mp4 (not the old v1 for Ep.1).", "Upload the thumbnail JPG from this pack.", "Set title (pick one), paste description, tags.", "Audience: Not made for kids. Category: Education.",
             "Language: English. Upload the .srt as the English caption track.", "Tick 'altered or synthetic content'.", "Add chapters (already inside the description).",
             "Playlist: Cosmic History. End screen: next episode + subscribe.", "Pin the comment below right after publishing."]


def build():
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
    t = doc.add_heading("Unsolved Universe", 0)
    p = doc.add_paragraph(); r = p.add_run("What we don't know yet."); r.italic = True; r.font.size = Pt(14)
    doc.add_paragraph("Upload pack: titles, thumbnails, descriptions, tags, pinned comments, chapters and checklists for every finished episode. Playlist: Cosmic History (Episodes 1-3).")
    doc.add_heading("Channel description (YouTube 'About')", 1)
    doc.add_paragraph("Some of the biggest questions are still open.\n\nUnsolved Universe is an animated channel about what we do NOT know yet, told honestly. Every video takes one real mystery. It shows what the evidence says, what scientists argue about, which explanations are still unproven, and where the real gaps are. No hype. No fake certainty.\n\nWe start with the cosmos (alien worlds, impossible galaxies, the planet inside the Earth) and will follow the unknown wherever it goes: the mind, the deep ocean, the origin of life, and more.\n\nNew videos every week. Each one ends with the question science still cannot answer. Subscribe, and keep the case open.")
    doc.add_paragraph("One-liner: Animated explainers on the biggest questions science hasn't solved yet.")
    doc.add_heading("Standard disclosure and settings", 2); doc.add_paragraph(DISCLOSURE)

    for ep in EPS:
        epdir = f"{CH}/{ep['dir']}"
        if not os.path.exists(f"{epdir}/words.json"): continue
        beats = json.load(open(f"{epdir}/beats.json")); S = beats["S"]; S = [0.0] + S[1:]
        write_srt(epdir, f"{epdir}/{ep['key']}_english.srt")
        doc.add_page_break()
        doc.add_heading(f"Episode {ep['number']}: {ep['titles'][0]}", 1)
        doc.add_paragraph(f"Video file: {ep['file']}   |   Length: {ts(beats['dur'])}   |   Captions: {ep['key']}_english.srt   |   Playlist: Cosmic History")
        doc.add_heading("Title options (best first)", 2)
        for i, tt in enumerate(ep["titles"], 1):
            doc.add_paragraph(f"{tt}   [{len(tt)} chars]", style="List Number")
        doc.add_heading("Thumbnail", 2)
        tp = f"{TH}/{ep['thumb']}"
        if os.path.exists(tp): doc.add_picture(tp, width=Inches(5.8))
        doc.add_paragraph(f"Text: {ep['thumb_text']}")
        doc.add_paragraph(f"Concept: {ep['thumb_note']}")
        doc.add_heading("Description (copy and paste)", 2)
        lines = [ep["hook"], ""] + ep["body"] + ["", "CHAPTERS"] + [f"{ts(S[l])} {name}" for l, name in ep["chapters"]]
        lines += ["", "SOURCES AND FURTHER READING"] + [f"- {s}" for s in ep["sources"]]
        lines += ["", "IMAGE CREDITS", ep["credits"][0], "", "NOTE: The narration is an AI-generated voice and the cartoon illustrations are AI-generated. Real space photographs are credited above.",
                  "", "We try to tell you what is known, what is argued about, and what is still guesswork. If you spot an error, tell us in the comments and we will pin a correction.",
                  "", "#space #science #astronomy #UnsolvedUniverse"]
        for ln in lines: doc.add_paragraph(ln)
        doc.add_heading("Tags", 2); doc.add_paragraph(", ".join(ep["tags"]) + f"   [{len(', '.join(ep['tags']))} chars]")
        doc.add_heading("Pinned comment", 2); doc.add_paragraph(ep["pinned"])
        doc.add_heading("Upload checklist", 2)
        for c in CHECKLIST: doc.add_paragraph(c, style="List Bullet")
    out = f"{ROOT}/output/new-explainer-channel/Unsolved_Universe_Upload_Pack.docx"
    doc.save(out); print("saved", out)


if __name__ == "__main__":
    build()
