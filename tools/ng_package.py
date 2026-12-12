"""Writes output/nageswaraswamy-temple/production_package.md: storyboard (from the real
edit), image plan, AI video prompts, music plan, graphics, thumbnails, fact check, checklist.

    .venv\\Scripts\\python tools\\ng_package.py
"""
import json

from pipeline.ledger import Ledger

SLUG = "nageswaraswamy-temple"
BUMP = 5.2
SECTIONS = {  # first cue id -> (section, music, ambience)
    "a01": ("1 Opening hook", "Tanpura drone fades in under a single temple bell; no melody", "Dawn birds, distant bell"),
    "b00": ("2 The Gopuram", "Drone + sparse veena phrases", "Street murmur, low"),
    "c00": ("3 The Chola connection", "Drone + slow flute line", "Soft wind"),
    "d00": ("4 Sculptures", "Veena, very sparse; let the images breathe", "Near silence, faint birds"),
    "e00": ("5 Entering the temple", "MUSIC DROPS OUT at 'We cross the threshold' -- ambience only", "Footsteps, bell, distant chanting"),
    "f00": ("6 The Mandapam", "Drone returns softly; light hand-percussion pulse under pillars", "Room tone, echo"),
    "g00": ("7 Unique architecture", "Drone; pause music under 'Look closer' cards", "Stone room tone"),
    "h00": ("8 Shiva shrine", "Drone + soft bell strikes; devotional but restrained", "Oil lamp crackle, distant chant"),
    "i00": ("9 Temple legends", "Flute over drone, storytelling feel", "Wind, water"),
    "j00": ("10 Chithirai sun", "Minimal drone; silence under 'what is documented?' card", "Morning birds"),
    "k00": ("11 Closing", "Drone swells gently, then the Ascension bell phrase", "Evening bells, crowd murmur"),
}
AI_PROMPTS = [
    ("Dawn aerial", "slow aerial drift over Kumbakonam at dawn, temple gopurams rising above low town roofs, Kaveri mist, first sunlight on towers"),
    ("Kumbakonam establishing", "wide static-to-slow-push shot of a Kumbakonam temple street at sunrise, flower sellers, a few devotees, painted gopuram at the end of the street"),
    ("Gopuram reveal", "slow vertical tilt up a multi-tiered painted South Indian gopuram with stucco deities, locked tripod, soft morning light"),
    ("Sculpture macro", "extreme close-up slow slide across a 9th-century Chola granite figure in a wall niche, raking side light revealing chisel marks"),
    ("Stone pillar tracking", "slow side-tracking shot along a row of carved granite pillars in a temple mandapam, light and shadow alternating"),
    ("Temple entrance", "handheld-stable walk-in through a stone temple gateway from a sunlit street into cool shade, threshold in foreground"),
    ("Corridor", "slow push down a long pillared temple corridor, painted ceiling above, a devotee walking away barefoot"),
    ("Mandapam", "wide locked-off shot of a pillared mandapam with an octagonal painted ceiling, dust in light beams, very slow push-in"),
    ("Shiva shrine atmosphere", "dim sanctum doorway glowing with oil lamps, smoke of camphor, no deity close-up, respectful distance"),
    ("Temple lamp close-up", "brass oil lamp flame close-up, shallow depth of field, stone wall behind, gentle flicker"),
    ("Chithirai sunlight visualization", "ARTISTIC VISUALIZATION (label on screen): early-morning sunbeam travelling along a straight stone corridor toward a dark inner doorway"),
    ("Sunset closing", "gopuram silhouette against a warm sunset sky, lamps being lit at the gate, birds returning, slow pull-back"),
]
STYLE = ("Ultra-realistic cinematic documentary footage of an ancient South Indian Hindu temple, authentic Tamil Nadu architecture, "
         "natural stone textures, realistic Indian environment, physically accurate lighting, subtle atmospheric haze, slow controlled "
         "camera movement, documentary cinematography, 4K, natural colors, respectful spiritual atmosphere, no fantasy architecture, "
         "no modern objects unless intentionally shown.")
FACTS = [
    ("Built in the 9th century under Aditya Chola I; c. 886 CE often cited", "Wikipedia (Nageswaraswamy Temple) citing temple histories; Commons photo notes 'begun in 886'", "Documented (date approximate)", "'History credits Aditya Chola... many sources date its beginning to around 886 CE'"),
    ("Among the four early extant Chola temples (with Koranganatha, Moovar Koil, Pullamangai)", "J.C. Harle (1958), via Wikipedia", "Scholarly (art history)", "'Harle counted it among the four early Chola temples still standing'"),
    ("Tall gopurams added in the Thanjavur Nayak period (16th c.)", "Wikipedia; general architectural history", "Documented/attributed", "'Historians attribute them to the Nayak period'"),
    ("Inscriptions record Chola, Nayak and Maratha contributions", "Wikipedia citing inscriptions", "Documented (epigraphic)", "as stated"),
    ("Inscriptions: centre of learning, Purva Mimamsa, provisions for teachers & students", "Tyagi (2013), via Wikipedia", "Documented (epigraphic)", "'According to those inscriptions...'"),
    ("Life-size wall figures may portray donors / royalty", "Rajarajan (2008), via Wikipedia", "Scholarly suggestion, uncertain", "'Scholars have suggested so, but no one can say for certain'"),
    ("Niche deities incl. Ardhanari, Brahma, Dakshinamurthy; epic scenes in low relief on plinth", "Wikipedia", "Architectural evidence", "as stated"),
    ("Sanctum on a padmopana (lotus base) carved with vitality", "Wikipedia (architectural description)", "Architectural evidence", "'Scholars note...'"),
    ("Nataraja shrine in the form of a chariot on wheels drawn by horses", "Wikipedia; photographs", "Architectural evidence", "as stated"),
    ("Sanctum and porch slightly below ground level (early Chola trait)", "Harle via Wikipedia", "Scholarly", "as stated"),
    ("Deity Nageswarar; goddess Periyanayagi; Pralayamkathanathar shrine", "Wikipedia; HR&CE", "Documented (temple)", "as stated"),
    ("Gangai Vinayagar image in Pala style", "Wikipedia", "Reported; not independently verified", "'is described as being in the Pala style'"),
    ("Tevaram: praised by Sambandar, Appar, Sundarar; 'Kudanthai Keezhkottam'; Paadal Petra Sthalam", "Wikipedia citing Tevaram texts", "Documented (literary)", "'are said to have praised'"),
    ("One of 12 Shiva temples linked to Mahamaham", "Wikipedia citing HR&CE Mahamaham 2004", "Documented", "as stated"),
    ("Festivals: Panguni Brahmotsavam, Maha Shivaratri, Pradosham", "Wikipedia", "Documented (temple practice)", "as stated"),
    ("Adisesha did penance at Kuvivanam and was restored by Parvati", "Temple tradition via Wikipedia", "Legend", "'tradition says... so the story goes'"),
    ("Takshaka and Karkotaka worshipped here; Naga Theertham", "Temple tradition via Wikipedia", "Legend", "'tradition also says'"),
    ("King Nala worshipped here as at Thirunallar", "Temple tradition", "Legend", "'a tradition holds'"),
    ("One-day four-temple Naga pilgrimage (Kudanthai, Thirunageswaram, Thirupamburam, Nagore)", "Wikipedia", "Popular belief/practice", "'a devotional practice is described'"),
    ("Sunlight falls on the deity in the first days of Chithirai", "Wikipedia (text also links sun rays to Panguni festival); temple lore", "Tradition; sources inconsistent; no measured study found", "Presented as tradition; on-screen note that sources differ"),
    ("Also called Surya Kottam", "Wikipedia", "Reported name", "'is also referred to as'"),
    ("Administered by Tamil Nadu HR&CE", "Wikipedia; HR&CE", "Documented", "(description only)"),
]


def main():
    b = json.load(open(f"briefs/{SLUG}.json", encoding="utf-8"))
    L = Ledger(f"work/{SLUG}/tts_index.json")
    rows, t, sec = [], BUMP, SECTIONS["a01"]
    for i, c in enumerate(b["cues"], 1):
        d = L.get({"kind": "tts", "id": c["id"], "text": c["text"], "voice": b["voice"], "rate": b["rate"],
                   "pitch": b["pitch"]})["meta"]["duration_s"]
        sec = SECTIONS.get(c["id"], sec)
        v = c["visual"]
        img = (v.get("src") or v.get("bg") or "").split("/")[-1]
        kind = {"bg": "Photo", "quote": "Text card over photo", "chapter": "Chapter card over photo"}[v["kind"]]
        motion = "slow zoom-out (~5%)" if v.get("motion") == "zoom_out" else "slow zoom-in (~5%)"
        if "bias_x" in v:
            motion += f", framed {'left' if v['bias_x'] < 0.45 else 'right' if v['bias_x'] > 0.55 else 'centre'}"
        onscreen = c.get("quote", {}).get("text") or (c["text"] if v["kind"] == "chapter" else "Tamil caption + EN subtitle")
        rows.append(f"| {i} | {int(t // 60)}:{t % 60:04.1f} | {d:.1f}s | {sec[0]} | {kind}: `{img}` | {motion} | {c['text']} | {c.get('en', '')} | {onscreen} | {sec[2]} | {sec[1]} | cross-dissolve 0.5s |")
        t += d
    img_use = {}
    for i, c in enumerate(b["cues"], 1):
        v = c["visual"]
        img_use.setdefault((v.get("src") or v.get("bg")).split("/")[-1], []).append(f"#{i}")
    md = [f"# Nageswaraswamy Temple, Kumbakonam — Production Package (ASCENSION)\n",
          f"**Recommended title:** {b['title']}  \n**Runtime:** ~{int(t // 60)}:{int(t % 60):02d} incl. 5.2 s ASCENSION intro · Tamil narration (ta-IN-ValluvarNeural, -20%, temple-hall reverb) · Tamil + English subtitles\n",
          "Alternate titles, full description, tags, hashtags, SEO keywords, pinned comment, community post and end screen: see `youtube_upload.txt`.\n",
          "Note on length: the brief's 1,900–2,200 words assumes English at documentary pace; the slow Tamil narration fills 15 minutes with ~1,000 Tamil words (~1,365 in the English subtitle translation).\n",
          "\n## Branding\n- **Opening:** existing ASCENSION card (black → gold 'ASCENSION' / 'The Sacred Journey', rising temple-bell signature, 5.2 s) — kept for channel consistency.\n- **Closing:** chapter card 'அடுத்த புனிதப் பயணம் வரை. ஓம் நமசிவாய.' / 'Until the next sacred journey.' over the gopuram, drone resolving.\n",
          "\n## Storyboard (the rendered edit — every shot)\n",
          "| # | Time | Dur | Section | Visual | Camera | Narration (Tamil) | English subtitle | On-screen text | SFX / ambience | Music | Transition |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|", *rows,
          "\n## Image placement plan\n| Image | Used in shots |\n|---|---|",
          *[f"| `{k}` | {', '.join(v)} |" for k, v in img_use.items()],
          "\nAll photos: slow 5 % Ken Burns zoom (in or out), no extra effects. `ng_u_*` = user-supplied photos (source to be confirmed); others Wikimedia Commons (credited in the description). Watermarked and low-resolution user photos were excluded.\n",
          "\n## AI video generation prompts (for future upgrades — not used in this render)\n", f"**Shared style:** {STYLE}\n",
          *[f"{i}. **{n}** — {p}. {STYLE}" for i, (n, p) in enumerate(AI_PROMPTS, 1)],
          "\n## Music & sound plan\n| Section | Music | Ambience |\n|---|---|---|",
          *[f"| {s} | {m} | {a} |" for s, m, a in SECTIONS.values()],
          "\nCurrent render: one continuous original tanpura drone (-24 dB under voice). The veena/flute/percussion layers above are suggestions for an editor with a licensed music library. Music should disappear for ~10 s at 'We cross the threshold' (shot e02) and under the 'எது உறுதியானது? எது மரபு?' card.\n",
          "\n## On-screen graphics\n- Opening title: ASCENSION intro card, then text card 'நாகேஸ்வரசுவாமி கோயில், கும்பகோணம்' (shot a06)\n- Location card: add lower-third 'Kumbakonam, Thanjavur district, Tamil Nadu' on shot a01 (optional overlay)\n- Historical timeline: shot c04 '9-ஆம் நூற்றாண்டு: சோழர். 16-ஆம் நூற்றாண்டு: நாயக்கர். பின்னர்: மராட்டியர்.'\n- Architecture labels: 'உற்றுப் பாருங்கள்' (g03), 'தாமரை அடித்தளம்' (g06b)\n- Legend labels: 'மரபுக் கதை' card (i01) introduces every legend as tradition\n- Chithirai sunlight: 'எது உறுதியானது? எது மரபு?' (j03). Optional diagram for an editor: top-down line from east gate → mandapam → sanctum with a sun icon, captioned 'traditional claim — not measured'\n- Closing title: k05 quote card + k07 'Until the next sacred journey'\n",
          "\n## Thumbnail concepts\n1. **(Recommended — rendered)** Life-size Chola figure `ng_figure_a`, dark gradient, text **'1100 ஆண்டு சோழர் கலை'**, kicker 'நாகேஸ்வரசுவாமி கோயில', Noto Serif Tamil Bold, white + gold. Human-like face = strong click signal, and it is the temple's unique feature.\n2. Stone wheel + horse `ng_chariot_wheel_horse`, text 'கல்லில் ஒரு தேர்'.\n3. Painted gopuram `ng_gopuram_east` against blue sky, text 'நாகேஸ்வரசுவாமி கோயில்'.\n4. Serpent hood `ng_naga_hood`, text 'நாகேஸ்வரர் ரகசியம்' (legend angle).\n5. Split: gopuram (Nayak) | Chola vimana, text '1100 ஆண்டுப் பயணம்'.\n",
          f"\n**AI prompt for the recommended thumbnail (optional re-make):** Close-up of an ancient life-size Chola granite sculpture of a graceful figure in a temple wall niche, Kumbakonam, warm raking late-afternoon light, deep shadows, cinematic, 16:9, empty dark space at bottom for Tamil title text, {STYLE}\n",
          "\n## Fact check\n| # | Claim | Source | Status | Wording used |\n|---|---|---|---|---|",
          *[f"| {i} | {c} | {s} | {st} | {w} |" for i, (c, s, st, w) in enumerate(FACTS, 1)],
          "\nRecommended before publishing: confirm the 886 CE date and the Chithirai/Panguni sunlight days with the temple office or the HR&CE temple page; have a native Tamil speaker review narration.\n",
          "\n## Editing checklist\n- [ ] Watch the full video once with sound (voice, drone, bell intro)\n- [ ] Upload `nageswaraswamy-temple.mp4`, set the thumbnail\n- [ ] Upload subtitles: `.ta.srt` (Tamil) and `.en.srt` (English)\n- [ ] Paste title / description / tags from `youtube_upload.txt`; chapters appear automatically\n- [ ] Tick 'Altered or synthetic content' (AI voice + AI sky/water art)\n- [ ] Add end screen (Subscribe + Sarangapani video)\n- [ ] Post pinned comment and community post\n- [ ] Upload the 4 Shorts over the next days; set Related video → this video\n- [ ] Confirm the source/licence of the user-supplied `ng_u_*` photos\n"]
    open(f"output/{SLUG}/production_package.md", "w", encoding="utf-8").write("\n".join(md))
    print("production_package.md:", len(rows), "storyboard shots")


if __name__ == "__main__":
    main()
