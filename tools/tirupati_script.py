r"""திருமலை திருப்பதி வேங்கடேஸ்வரர் (Tirumala Tirupati Venkateswara) — Ascension long video, ~20 min. VERSION 2 (rewrite 2026-10-18).
Voice: Pallavi (ta-IN-PallaviNeural). Measured pace on the last render: 1,768 words = 23:22 of audio -> 75.6 words/min.
Budget: ~1,500 words -> ~19:50. Channel intro goes at the INTRO marker, the first cue boundary at or after 4:00 of real audio,
at a cliffhanger (the builder also enforces >= 4:00).
Riddle hook (three questions, all answered): the god in debt / why Varaha first / why no weapons.
Skipped on purpose (user): the Mahant / 1843 / 1933 administration segment and the Buddhist-shrine theory.

RAW tuple: (slug, tamil_line [optional trailing "[label]"], english_subtitle, visual_note).
The cue's visual key is built as f"tp{index:02d}_{slug}" so every key is unique (one image per cue, no repeats).
SCRIPT keeps the old pipeline format: (visual_key, tamil_line, english_subtitle); (H, title) headers; (INTRO, note) marker.
VISUAL_NOTES[visual_key] = one-line image brief (subject + angle).
Labels: [புராணம்] Purana, [மரபு] temple/community tradition, [வரலாறு] literary or inscriptional record,
[நம்பிக்கை] devotees' belief, [விளக்கம்] interpretation.

    .venv\Scripts\python tools\tirupati_script.py   -> output/Ascention/tirupati/tp_tamil_script.md + tp_english_subtitles.md + word count
"""
import os
import re

H = "##"
INTRO = "@@INTRO"
TAG = {"புராணம்": "புராணம்", "மரபு": "மரபு", "வரலாறு": "வரலாறு", "நம்பிக்கை": "பக்தர்களின் நம்பிக்கை", "விளக்கம்": "விளக்கம்"}

# H chapter map: chapter number -> (Tamil title, English title)
CHAPTERS = {
    1: ("நள்ளிரவில் ஒரு மலையேற்றம்", "A midnight climb"),
    2: ("முதலில் வந்தவர்", "The one who came first"),
    3: ("கடவுளை உதைத்த முனிவர்", "The sage who kicked a god"),
    4: ("அவள் இல்லாத வைகுண்டம்", "Vaikuntha without her"),
    5: ("புற்றும் திருமணமும்", "The anthill and the wedding"),
    6: ("யாரை முதலில் வணங்குவது?", "Whom do you bow to first?"),
    7: ("கல்லில் பேசும் தமிழ்", "The Tamil on the walls"),
    8: ("மூடிய கதவு, ஓர் இரவு", "A closed door, one night"),
    9: ("பொன்னும் பாடலும் வெற்றுத் தேரும்", "Gold, songs and an empty chariot"),
    10: ("தாயம் ஆடிய துறவி", "The saint who played dice"),
    11: ("கடன் யாருடையது?", "Whose debt is it?"),
    12: ("மலையை விட்டு இறங்கும் முன்", "Before you come down"),
}

RAW = [
    # ======== 1: scene + riddle hook (0:00 - ~1:30) ========
    (H, "நள்ளிரவில் ஒரு மலையேற்றம்"),
    ("climber", "ஒருவரைக் கற்பனை செய்யுங்கள். நள்ளிரவு. மலைப்படிகளில் மெதுவாக ஏறுகிறார்.",
     "Picture a man. Midnight. He is slowly climbing the hill steps.",
     "A lone figure from behind climbing lamp-lit stone steps in the dark, low angle"),
    ("letter", "சட்டைப்பையில் ஒரு கடிதம். கடன் கேட்டு வந்தது. கால்கள் நடுங்குகின்றன. ஆனால் நிற்கவில்லை.",
     "In his shirt pocket is a letter demanding repayment. His legs shake. But he does not stop.",
     "Close-up of a folded paper in a worn shirt pocket, hand trembling over it"),
    ("hope", "ஏனென்றால், இந்த மலை உச்சியில் ஒருவர் இருக்கிறார். அவரிடம் சொன்னால் போதும் என்று நம்புகிறார்.",
     "Because at the top of this hill is someone. He believes it is enough just to tell him.",
     "Wide misty hill ridge at pre-dawn with a faint golden glow at the summit"),
    ("god_in_debt", "ஆனால், அந்த இறைவனே கடனில் இருக்கிறார் என்கிறது ஒரு மரபு! [மரபு]",
     "But a tradition says that very god is himself in debt!",
     "The golden temple vimana glinting, seen through the branches of a forest"),
    ("richest", "உலகின் செல்வமிக்க கோயில்களில் ஒன்று என்று பரவலாகச் சொல்லப்படும் திருமலை. அங்கே ஒரு கடனாளியா?",
     "Tirumala, widely called one of the richest temples in the world. And there, a debtor?",
     "Stream of pilgrims dropping offerings into a large hundi, overhead angle"),
    ("q1", "யாரிடம் வாங்கினார்? எதற்காக? இது முதல் கேள்வி.",
     "Whom did he borrow from? Why? That is the first question.",
     "A heavy old ledger book open on a wooden desk lit by an oil lamp"),
    ("q2", "இரண்டாவது கேள்வி இன்னும் விசித்திரம். இறைவனைப் பார்க்கப் போகிறீர்கள். ஆனால் அதற்கு முன், வேறொருவரை வணங்க வேண்டும் என்கிறது மரபு. யார் அவர்?",
     "The second question is stranger. You go to see the god. But tradition says you must first bow to someone else. Who?",
     "Two shrine doorways side by side, one lit, one in shadow, pilgrim hesitating between them"),
    ("q3", "மூன்றாவது கேள்வி, ஒரு இரவைப் பற்றியது. ராமானுஜர் காலத்து இரவு. அப்போது இறைவனின் கைகளில் ஆயுதமே இல்லை என்கிறார்கள். ஏன்?",
     "The third question is about one night, in the age of Ramanuja. They say the god's hands then held no weapons. Why?",
     "Two empty open palms of a dark stone idol, lit from the side"),
    ("promise", "மூன்றுக்கும் பதில் சொல்கிறேன். ஒன்றும் விடாமல். வழியில், யாருமே ஏறாத ஒரு தேரையும் சந்திப்போம். ஆனால் முதலில், இந்த மலை தோன்றிய காலத்துக்குப் போக வேண்டும்.",
     "I will answer all three, leaving nothing out. Along the way we will meet a chariot with nobody in it. But first we must go back to the time this hill was born.",
     "Dark ocean surface at night, a single beam of light cutting down through water"),

    # ======== 2: Varaha (~1:30 - 2:15) ========
    (H, "முதலில் வந்தவர்"),
    ("drowned_earth", "பூமியே கடலுக்குள் மூழ்கிய காலம். பூமிதேவி அடியாழத்தில் சிக்கிக்கொண்டாள் என்கிறது புராணம். [புராணம்]",
     "A time when the Earth itself sank beneath the sea. The Purana says Bhudevi was trapped in the depths.",
     "Painterly devotional: a goddess figure sinking in deep blue cosmic waters, seen from above"),
    ("varaha_rises", "அப்போது திருமால், வெண்ணிற வராகமாக, காட்டுப்பன்றியாக எழுந்தார். தந்தங்களில் பூமியைத் தூக்கினார். [புராணம்]",
     "Then Vishnu rose as a white boar, Varaha. He lifted the Earth on his tusks.",
     "Painterly devotional: huge white boar bursting from waves, Earth balanced on his tusks, low angle"),
    ("varaha_hill", "மீட்ட பின் எங்கே தங்குவது? அவர் தேர்ந்தெடுத்தது இந்த மலை என்கிறது வேங்கடாசல மகாத்மியம். [புராணம்]",
     "Where to rest after the rescue? The Venkatachala Mahatmya says he chose this hill.",
     "Seven-peaked hill range at sunset in aerial view, long shadows"),
    ("remember_first", "இதை நினைவில் வையுங்கள். இந்தக் கதையில், இந்த மலையில் முதலில் தங்கியவர் வராகர். வேங்கடேசர் அல்ல.",
     "Remember this. In this story, the first one to settle on this hill was Varaha, not Venkateswara.",
     "Ancient carved stone boar relief on a temple wall, macro on the tusk"),
    ("serpent_hill", "இந்த மலையே ஆதிசேஷன் என்கிறது மரபு. ஏழு சிகரங்கள், அவனுடைய ஏழு தலைகள். இறைவன் இருப்பது, ஏழாவது சிகரமான வேங்கடாத்ரியில். [மரபு]",
     "Tradition says the hill itself is Adisesha. The seven peaks are his seven heads. The god sits on the seventh, Venkatadri.",
     "Mountain ridge shaped like a coiled serpent, blue-hour haze, wide"),

    ("walk_serpent", "ஏறும்போது ஒரு நாகத்தின் முதுகில் நடக்கிறோம் என்று பக்தர்கள் நினைக்கிறார்கள். [நம்பிக்கை]",
     "Climbing, devotees feel they are walking on the back of a great serpent.",
     "Pilgrims barefoot on a steep winding stone path, ground-level angle on their feet"),
    # ======== 3: Bhrigu (~2:15 - 3:50) ========
    (H, "கடவுளை உதைத்த முனிவர்"),
    ("yagna_fire", "இப்போது ஒரு பெரிய யாகம். முனிவர்களுக்கு ஒரு சிக்கல். முதல் பலன் யாருக்கு? பிரம்மாவுக்கா, சிவனுக்கா, விஷ்ணுவுக்கா? [புராணம்]",
     "Now a great sacrifice. The sages had a problem. Who gets the first fruit? Brahma, Shiva or Vishnu?",
     "Sacrificial fire pit with rising flames and sages' silhouettes, eye-level"),
    ("bhrigu_sent", "முடிவெடுக்க முடியவில்லை. அதனால் பிருகு முனிவரை அனுப்பினார்கள். மூவரையும் சோதித்து வா என்று.",
     "They could not decide. So they sent the sage Bhrigu: go and test all three.",
     "A lean ascetic walking away on a forest path, staff in hand, back view"),
    ("judge_test", "சோதிக்கப்படுவது கடவுள்கள். சோதிப்பவரோ ஒரு முனிவர். இது எங்கே போய் முடியும் என்று நினைக்கிறீர்கள்?",
     "The ones tested are gods. The tester is a sage. Where do you think this will end?",
     "Three empty carved thrones in a row in a hall of columns, dramatic shaft of light"),
    ("vaikuntha_ignored", "வைகுண்டம். பிருகு உள்ளே நுழைகிறார். திருமால் தன்னைக் கவனிக்கவில்லை என்று முனிவர் கருதினார்.",
     "Vaikuntha. Bhrigu walks in. The sage felt Vishnu had not noticed him.",
     "Painterly devotional: a luminous heavenly hall, Vishnu reclined, sage standing at the edge"),
    ("the_kick", "கோபம் தலைக்கேறியது. அடுத்த நொடி, முனிவர் தன் காலால், கடவுளின் மார்பிலேயே உதைத்தார்! [புராணம்]",
     "Anger rose to his head. The next moment the sage kicked the god, right on the chest!",
     "Painterly devotional: a raised bare foot mid-strike, motion blur, dramatic red tones"),
    ("lakshmi_dwells", "கடவுளையே உதைப்பதா? இன்னும் கேளுங்கள். அந்த மார்பு, லட்சுமி தேவி வாழும் இடம்.",
     "Kicking a god? Hear more. That chest is where Goddess Lakshmi lives.",
     "Painterly devotional: Lakshmi seated on a lotus, glowing, close portrait"),
    ("holds_foot", "திருமால் என்ன செய்வார்? சினப்பாரா? சபிப்பாரா? இல்லை. முனிவரின் பாதத்தைப் பிடித்து வருடினார் என்கிறது கதை. [மரபு]",
     "What will Vishnu do? Rage? Curse? No. The story says he took the sage's foot and gently soothed it.",
     "Painterly devotional: Vishnu's hands cradling a sage's foot, soft lamp light"),
    ("eye_of_pride", "ஒரு வடிவம் இன்னும் வியப்பானது. முனிவரின் பாதத்தில் இருந்த ஆணவத்தின் கண்ணை அவர் அழுத்தினாராம். முனிவர் தன் தவறை உணர்ந்தார். [மரபு]",
     "One version is stranger still. He pressed the eye of pride on the sage's sole, and the sage saw his mistake.",
     "Macro of a bare sole with a faint painted eye mark, devotional illustration style"),
    ("remember_calm", "இங்கே நினைவில் வையுங்கள். உதை வாங்கிய கடவுள், பதிலுக்குக் கோபப்படவில்லை.",
     "Remember this. The god who was kicked did not strike back in anger.",
     "A single oil lamp flame steady against a dark stone wall"),
    ("lakshmi_cannot", "ஆனால் ஒருவரால் மன்னிக்க முடியவில்லை. லட்சுமி. தன் இடமே அவமதிக்கப்பட்டதாக உணர்ந்தாள்.",
     "But one could not forgive. Lakshmi. She felt her own place had been insulted.",
     "Painterly devotional: Lakshmi turning away, lotus petals drifting, rear three-quarter"),
    ("lakshmi_leaves", "அவள் வைகுண்டத்தை விட்டு வெளியேறினாள். எங்கே போனாள்? கதைகள் வேறுபடுகின்றன. [மரபு]",
     "She left Vaikuntha. Where did she go? The stories differ.",
     "A lotus floating alone on a dark river, mist, wide empty frame"),

    # ======== 4: cliffhanger (~3:50 - 4:15) ========
    (H, "அவள் இல்லாத வைகுண்டம்"),
    ("descends", "செல்வத்தின் தேவி இல்லாத வைகுண்டத்தில், திருமால் நிற்கவில்லை. அவளைத் தேடி, பூமிக்கு இறங்கினார். [புராணம்]",
     "In a Vaikuntha without the goddess of wealth, Vishnu did not stay. He came down to Earth to look for her.",
     "Painterly devotional: a figure descending through clouds toward a green earth, golden rays"),
    ("srinivasa_arrives", "சீனிவாசனாக இந்த மலைக்கு வந்தார். கையில் எதுவும் இல்லாமல். செல்வத்தின் தேவியைத் தேடி வந்தவர், கையில் காசில்லாமல் நிற்கிறார்!",
     "As Srinivasa he reached this hill, with nothing in his hands. He came seeking the goddess of wealth, and he stands without a coin!",
     "Lone dark figure standing at a forest clearing at dusk, empty hands visible"),
    ("anthill", "அவர் தங்கிய இடம் அரண்மனை அல்ல. ஒரு புற்று. [மரபு]",
     "His home was no palace. It was an anthill.",
     "A tall red-earth termite mound in a forest, shaft of low light, macro texture"),
    ("foster_mother_hint", "அங்கே அவரைப் பிள்ளையாகக் கவனித்தவள் ஒருத்தி. அவள் போய்க் கேட்ட ஒரு வார்த்தைதான், இறைவனைக் கடனுக்குள் தள்ளியது. [மரபு]",
     "There was a woman who cared for him like a child. One request she went to make is what pushed the god into debt.",
     "An old woman's hands offering a clay pot of milk, dark background, tight crop"),
    (INTRO, "CHANNEL INTRO / BUMPER HERE (first cue boundary >= 4:00 of real audio)"),

    # ======== 5: anthill and wedding ========
    (H, "புற்றும் திருமணமும்"),
    ("vakula", "அந்த வளர்ப்புத் தாயின் பெயர், வகுளா தேவி என்கிறார்கள். [மரபு]",
     "The foster mother's name, they say, was Vakula Devi.",
     "A woman in simple cotton sari lighting a lamp at a forest hut, side profile"),
    ("akasha_raja", "அந்தப் பகுதியை ஆண்டவன் ஆகாசராஜன். அவன் மகள் பத்மாவதி, லட்சுமியின் அம்சம் என்கிறார்கள். [மரபு]",
     "The land's ruler was Akasha Raja. His daughter Padmavati is said to be a form of Lakshmi.",
     "Painterly devotional: a young princess on a palace terrace holding a lotus, evening"),
    ("asking_hand", "சீனிவாசன் மனம் அவளிடம் சென்றது. வகுளா தேவி, அரண்மனைக்குப் பெண் கேட்கப் புறப்பட்டாள். [மரபு]",
     "Srinivasa's heart went to her. Vakula Devi set out for the palace to ask for her hand.",
     "Woman walking a long palace corridor of pillars toward a distant doorway, rear view"),
    ("king_agrees", "அரசன் சம்மதித்தான். தமிழில் இந்தத் தாயாரை, அலர்மேல் மங்கை என்றும் சொல்வார்கள். தாமரையில் வாழும் மங்கை.",
     "The king agreed. In Tamil this Thayar is also called Alarmel Mangai, the lady who dwells on the lotus.",
     "Pink lotus blooming on a still temple pond at sunrise, close"),
    ("real_problem", "சம்மதம் கிடைத்தது. இப்போதுதான் உண்மையான சிக்கல். ஓர் இளவரசியின் திருமணம். செலவு பெரிது. சீனிவாசனிடம் ஒரு காசும் இல்லை.",
     "Consent was won. Now came the real problem. A princess's wedding costs a great deal. Srinivasa had not a coin.",
     "Empty wooden bowl and an empty cloth bag on bare ground, overhead"),
    ("why_loan", "வைகுண்டத்தின் செல்வம் முழுவதும் அவருடையதுதானே? பின் ஏன் கடன்? மனிதனாக வந்தவருக்கு, மனிதனின் செலவு என்று மரபு பார்க்கிறது. [விளக்கம்]",
     "Was not all Vaikuntha's wealth his? Why a loan, then? Tradition reads it so: one who comes as a human bears a human's cost.",
     "Heap of antique gold coins and jewels seen as if far away through a hazy doorway"),
    ("kubera", "செல்வத்தின் அதிபதி குபேரன். அவரிடம் கடன் வாங்கினார் என்கிறது மரபு. [மரபு]",
     "The lord of wealth, Kubera. Tradition says Srinivasa borrowed from him.",
     "Painterly devotional: Kubera seated amid treasure chests, mongoose at his side, warm glow"),
    ("kali_interest", "கலியுகம் முடியும் வரை வட்டி கட்டுவேன் என்று வாக்குக் கொடுத்தாராம். அசல், அதன் பிறகு. [மரபு]",
     "He promised to pay interest until the end of the Kali age. The principal, after that.",
     "An hourglass with golden sand against a dark stone background, macro"),
    ("pause_think", "நிறுத்தி யோசியுங்கள். கலியுகம் இன்னும் முடியவில்லை. அப்படியென்றால், இந்தக் கடன்? இதன் மீதிப் பதிலை முடிவில் சொல்கிறேன்.",
     "Stop and think. The Kali age has not ended. So this debt? I will give the rest of the answer at the end.",
     "Close-up of a hand-written promissory palm-leaf manuscript, shallow focus"),
    ("outline_only", "கதையின் விவரங்கள் மூலத்துக்கு மூலம் மாறுகின்றன. தேவர்களும் திருமணத்துக்கு வந்தனர் என்று சில வடிவங்கள் சொல்கின்றன. நான் பொதுவான சட்டகத்தை மட்டும் சொல்கிறேன். [மரபு]",
     "The details change from source to source. Some versions say the gods too attended the wedding. I give only the common outline.",
     "Wedding mandapam decorated with banana stems and flower garlands, empty, warm light"),
    ("tiruchanur", "பத்மாவதி தாயாரின் கோயில், திருப்பதி அருகே திருச்சானூரில் உள்ளது. அங்கும் வணங்கினால்தான் யாத்திரை நிறைவு என்று பக்தர்கள் கருதுகிறார்கள். [நம்பிக்கை]",
     "Padmavati Thayar's temple is at Tiruchanur near Tirupati. Devotees feel the pilgrimage is complete only after worshipping there too.",
     "Temple gopuram and tank at Tiruchanur at golden hour, devotees on the steps"),

    # ======== 6: Q2 answered; sanctum ========
    (H, "யாரை முதலில் வணங்குவது?"),
    ("so_far_purana", "இதுவரை புராணம். இனி, நீங்கள் நேரில் காணப்போவதற்கு வாருங்கள். இரண்டாவது கேள்வி நினைவிருக்கிறதா?",
     "So far, the Purana. Now come to what you will see in person. Do you remember the second question?",
     "Pilgrim crowd at the temple entrance gate, seen from above, morning"),
    ("pushkarini", "கோயிலின் குளம், சுவாமி புஷ்கரிணி. அதன் வடக்குக் கரையில், ஆதி வராக சுவாமி கோயில். [வரலாறு]",
     "The temple tank, Swami Pushkarini. On its northern bank stands the Adi Varaha Swami temple.",
     "Still temple tank with stone steps and a small shrine on the far bank, wide, mist"),
    ("same_varaha", "வராகர். பூமியைக் கடலிலிருந்து தூக்கியவர். தொடக்கத்தில் நாம் பார்த்த அதே வராகர்.",
     "Varaha. The one who lifted the Earth from the sea. The same Varaha we met at the start.",
     "Boar-form idol of Varaha in a dim sanctum, oil lamp light on the tusk, front view"),
    ("asked_place", "ஏன் இவரிடம் முதலில்? கலியுகத் தொடக்கத்தில் சீனிவாசன் வராகரிடம் போய், தங்க இடம் கேட்டார் என்கிறது மரபு. [மரபு]",
     "Why him first? Tradition says at the start of the Kali age Srinivasa went to Varaha and asked for a place to stay.",
     "Painterly devotional: a humble figure bowing before a great white boar, forest backdrop"),
    ("first_bell", "வராகர் தன் இடத்தையே கொடுத்தார். நன்றியாக, முதல் மணி, முதல் பூஜை, முதல் நைவேத்தியம் வராகருக்கே என்று வாக்களித்தார் என்கிறார்கள். [மரபு]",
     "Varaha gave his own place. In gratitude, they say, Srinivasa promised the first bell, first puja and first offering to Varaha.",
     "A brass temple bell swinging, rope held by a hand, tight crop"),
    ("check_notice", "இன்றைய நடைமுறை விவரங்களுக்கு, கோயிலின் அறிவிப்பைப் பாருங்கள். ஆனால் கதையின் செய்தி தெளிவு.",
     "For today's exact practice, check the temple's own notices. But the story's message is clear.",
     "Temple notice board with Telugu and Tamil text, blurred devotees behind"),
    ("host_honour", "ஏழுமலையான் இங்கே இடம் கேட்டு வந்தவர். இடம் கொடுத்தவருக்கே முதல் மரியாதை!",
     "The Lord of the Seven Hills came here asking for a place. The first honour goes to the one who gave it!",
     "Two lamps side by side, the smaller one lit first, dark stone background"),
    ("golden_vimana", "இப்போது கருவறையை நோக்கி. பொன் வேய்ந்த விமானம், ஆனந்த நிலையம். அதன் கீழ் வேங்கடேசர், கிழக்கு நோக்கி.",
     "Now toward the sanctum. The gilded vimana, Ananda Nilayam. Beneath it Venkateswara stands facing east.",
     "The gold-plated Ananda Nilayam vimana against blue sky, upward angle"),
    ("seconds_only", "ஒன்று முன்கூட்டியே சொல்கிறேன். தரிசனம் சில நொடிகள்தான். வரிசை நகர்ந்துகொண்டே இருக்கும்.",
     "One thing I tell you in advance. Darshan lasts only moments. The queue keeps moving.",
     "Long barricaded queue corridor with pilgrims shuffling forward, depth perspective"),
    ("jarugandi", "ஜருகண்டி, ஜருகண்டி என்று குரல் கொடுப்பார்கள். தெலுங்கில் அதன் பொருள், நகருங்கள். கோடிக்கணக்கானோருக்கு ஒரே கருவறை.",
     "They call out jarugandi, jarugandi. In Telugu it means, keep moving. Millions share one sanctum.",
     "Temple attendant's raised hand guiding the line, motion-blurred crowd, side angle"),
    ("lakshmi_chest", "மார்பில் லட்சுமி தேவி எழுந்தருளியிருக்கிறாள் என்று பக்தர்கள் வணங்குகிறார்கள். பிருகு உதைத்த இடமே அது என்பதும் ஒரு நம்பிக்கை. [நம்பிக்கை]",
     "Devotees worship Lakshmi as present on his chest. That it is the very spot Bhrigu struck is also one belief.",
     "Garlands of flowers in saffron and white, dense macro, shallow focus"),

    ("ocean_sound", "கருவறையில் கடலின் ஒலி கேட்பதாகச் சிலர் சொல்வார்கள். யாரும் அதை உறுதிப்படுத்தவில்லை. இது நம்பிக்கை மட்டுமே. [நம்பிக்கை]",
     "Some say the sound of the sea is heard in the sanctum. No one has confirmed it. It is belief only.",
     "Gentle sea waves at dawn on an empty shore, long exposure, wide"),
    ("suprabhatam", "ஒவ்வொரு விடியலும், வேங்கடேச சுப்ரபாதம் என்ற பாடலோடு தொடங்குகிறது. இறைவனைத் துயில் எழுப்பும் பாடல்.",
     "Every dawn begins with the song Venkatesa Suprabhatam, the song that wakes the god.",
     "Pre-dawn courtyard with a single priest lighting lamps, blue hour, wide"),
    # ======== 7: Tamil connection, evidence ladder ========
    (H, "கல்லில் பேசும் தமிழ்"),
    ("tamil_border", "இனி வருவது, தமிழராகிய நமக்கு நெருக்கமானது. தமிழ் வழங்கிய நிலத்தின் வடக்கு எல்லை எது தெரியுமா? இதே மலை. வேங்கடம். [வரலாறு]",
     "What follows is close to us as Tamils. Do you know the northern border of the Tamil land? This very hill. Venkatam.",
     "Old palm-leaf manuscript with Tamil script, tilted, warm side light"),
    ("tolkappiyam", "வடவேங்கடம் தென்குமரி. தொல்காப்பியப் பாயிரத்தில் வரும் இந்த வரியின் ஒரு முனையே, இந்த மலைதான். [வரலாறு]",
     "Vada Venkadam, Then Kumari. In the preface to the Tolkappiyam, one end of that line is this hill.",
     "Map-like aerial of the Eastern Ghats fading south toward the sea, soft haze"),
    ("silappadikaram", "சிலப்பதிகாரமும் வேங்கட மலையைக் குறிப்பிடுகிறது. நெடியோன் குன்றம் இதுவே என்று பலர் கருதுகிறார்கள். சிலர் மறுக்கிறார்கள். [வரலாறு]",
     "The Silappadikaram also names the Venkata hill. Many think the hill of the Tall One is this one. Some disagree.",
     "Carved stone scene of a poet reciting before a king, relief panel, raking light"),
    ("name_not_age", "கவனம். இது மலைக்குப் பெயர் இருந்ததை மட்டுமே காட்டுகிறது. கோயிலின் வயதை அல்ல.",
     "Careful. This shows only that the hill had a name. Not the age of the temple.",
     "A weathered stone signpost with worn lettering in a forest, low angle"),
    ("alvars", "பின்னர் ஆழ்வார்கள் திருவேங்கடத்தைப் பாடினார்கள். திவ்ய பிரபந்தத்தில் இது முக்கியத் திருத்தலம். [வரலாறு]",
     "Later the Alvars sang of Thiruvengadam. In the Divya Prabandham it is a major holy place.",
     "Painterly: Alvar saint figure in devotional pose singing beneath a banyan tree, dusk"),
    ("rigveda", "வைணவ மரபு, ரிக் வேதத்தின் ஒரு பாடலையும் இந்த மலையோடு இணைத்துப் படிக்கிறது. அது மரபின் வாசிப்பு. அறிஞர் எல்லோரின் முடிவு அல்ல. [மரபு]",
     "The Vaishnava tradition also reads a Rig Veda hymn as pointing to this hill. That is the tradition's reading, not every scholar's conclusion.",
     "Fire altar smoke curling beside old Sanskrit palm-leaf bundles, side light"),
    ("wall_inscriptions", "கோயிலின் சுவர்களில் சுமார் அறுநூற்று நாற்பது கல்வெட்டுகள் என்கிறார்கள். பெரும்பாலானவை தமிழில் என்கிறது ஒரு பதிவு. [வரலாறு]",
     "About six hundred and forty inscriptions cover the temple walls, they say. One account says most are in Tamil.",
     "Temple wall densely covered in carved inscription lines, raking light, close"),
    ("telugu_land_tamil", "தெலுங்கு பேசும் நிலத்தில் உள்ள கோயிலின் சுவர்களில், தமிழ் எழுத்துக்கள் அதிகம்! பலர் அறியாத செய்தி.",
     "On the walls of a temple in a Telugu-speaking land, Tamil letters outnumber the rest! News that many do not know.",
     "Macro of a single carved Tamil character in stone, fingertip tracing it"),
    ("samavai", "அவற்றில் ஒன்று, பல்லவ அரசி சாமவையின் கொடையைப் பதிவு செய்கிறது என்று சொல்லப்படுகிறது. கி.பி. தொள்ளாயிரத்து அறுபத்தாறு. நகைகள், நிலம், திருவிழாக்களுக்காக. [வரலாறு]",
     "One is said to record a gift by the Pallava queen Samavai, in 966 CE. Jewels and land, for the festivals.",
     "Painterly: queen placing jewels into a temple priest's hands, historical court scene"),
    ("what_proves", "இதிலிருந்து தெரிவது: அப்போதே கோயில் இருந்தது; திருவிழாக்கள் நடந்தன. தெரியாதது: கோயில் எப்போது தொடங்கியது. கல்வெட்டு ஒரு கொடையை மட்டுமே பதிவு செய்கிறது.",
     "What it shows: the temple already stood, and festivals were held. What it does not show: when the temple began. An inscription records only a gift.",
     "Stone slab with a clean break line across carved text, dramatic side light"),
    ("tondaiman", "கோயிலைக் கட்டியவர் தொண்டைமான் மன்னன், ஒரு கனவுக்குப் பிறகு என்கிறது மரபு. தேதி எதுவும் இல்லை. [மரபு]",
     "Tradition says King Tondaiman built the temple after a dream. No date is given.",
     "Painterly: a sleeping king on a palace bed, a soft golden vision in the air above"),
    ("remember_tondaiman", "இந்தப் பெயரை நினைவில் வையுங்கள். தொண்டைமான். மூன்றாவது கேள்வியில், இவர் திரும்ப வருகிறார்.",
     "Remember this name. Tondaiman. He returns in the third question.",
     "A bronze royal crown resting alone on dark velvet, tight crop"),

    # ======== 8: Q3 Ramanuja's night ========
    (H, "மூடிய கதவு, ஓர் இரவு"),
    ("third_question", "இப்போது மூன்றாவது கேள்வி. ஒரு இரவு. ஒரு மூடிய கதவு.",
     "Now the third question. One night. One closed door.",
     "Massive wooden temple door with iron studs, shut, night, straight-on"),
    ("ramanuja_bio", "ஸ்ரீபெரும்புதூரில் பிறந்த ராமானுஜர், இந்த மலையோடு நெருங்கிய தொடர்பு உடையவர் என்கிறது மரபு. [மரபு]",
     "Ramanuja, born at Sriperumbudur, is closely tied to this hill, says tradition.",
     "Gopuram of a Sriperumbudur-style temple at golden hour, low angle from the street"),
    ("who_stands", "மரபு சொல்கிறது: ஒரு காலத்தில், கருவறையில் நிற்பவர் யார் என்றே சர்ச்சை எழுந்தது. சிவனா? திருமாலா? [மரபு]",
     "Tradition says there was a time when people argued over who stands in the sanctum. Shiva? Or Vishnu?",
     "Split composition: a lingam and a Vishnu idol on either side of a stone pillar"),
    ("no_weapons_snakes", "கைகளில் ஆயுதம் இல்லை. உடலில் நாக அணிகலன்கள். இரு தரப்பும் வாதிட்டன.",
     "No weapons in his hands. Serpent ornaments on his body. Both sides argued.",
     "Close-up of a serpent ornament coiled on a stone idol's arm, bright rim light"),
    ("identity_at_stake", "கோயிலின் அடையாளமே கேள்விக்குள்ளான தருணம்! இரு தரப்பும் ராமானுஜரிடம் தீர்ப்புக் கேட்டனர்.",
     "The very identity of the temple was in question! Both sides asked Ramanuja for a verdict.",
     "Painterly: Ramanuja-era acharya in saffron robes seated among arguing priests (devotional art style)"),
    ("arrangement", "அவர் ஓர் ஏற்பாடு செய்தார் என்கிறது கதை. சங்கும் சக்கரமும், திருமாலின் அடையாளங்கள். சில வடிவங்களில் சிவனின் ஆயுதங்களும். [மரபு]",
     "The story says he made an arrangement. The conch and discus, signs of Vishnu. In some versions, Shiva's weapons too.",
     "Conch shell and discus laid on a silk cloth on a stone floor, overhead"),
    ("door_shut_night", "எல்லாவற்றையும் கருவறையில் வைத்தார்கள். கதவை மூடினார்கள். இரவு முழுவதும்.",
     "All were placed in the sanctum. The door was shut. For the whole night.",
     "Bolt being slid across a heavy temple door, tight, dim lantern glow"),
    ("waiting_outside", "வெளியே காத்திருந்தவர்களை நினைத்துப் பாருங்கள். எல்லோர் மனதிலும் ஒரே கேள்வி. காலையில் கதவு திறக்கும்போது, என்ன இருக்கும்?",
     "Think of those waiting outside. One question in every mind. When the door opens at dawn, what will be there?",
     "Silhouettes of men sitting on a dark temple courtyard floor under the stars, wide"),
    ("dawn_opens", "கதவு திறந்தது. சங்கும் சக்கரமும், இறைவனின் கைகளில்! என்கிறது அந்த மரபு. அவர் திருமால் என்பது அப்படித் தீர்ந்தது. [மரபு]",
     "The door opened. The conch and discus were in the god's hands! says that tradition. So it was settled that he is Vishnu.",
     "Doors swinging open to a blaze of golden sanctum light, silhouetted onlookers"),
    ("but_before", "ஆனால் ஒரு கேள்வி மிஞ்சுகிறது. அதற்கு முன், அவர் ஏன் ஆயுதம் இல்லாமல் நின்றார்?",
     "But one question remains. Before that, why did he stand without weapons?",
     "Empty hooks and a bare stone alcove where weapons might be kept, dramatic light"),
    ("lent_weapons", "இன்னொரு மரபு பதில் சொல்கிறது. தொண்டைமான் சக்கரவர்த்தி ஒரு போரில் சிக்கியபோது, இறைவன் தன் சங்கையும் சக்கரத்தையும் அவருக்கே கொடுத்துவிட்டார். [மரபு]",
     "Another tradition answers. When King Tondaiman was caught in a war, the god gave his own conch and discus to him.",
     "Painterly devotional: a divine hand passing a glowing discus to a kneeling king on a battlefield"),
    ("tondaiman_returns", "தொண்டைமான் பெயர் நினைவிருக்கிறதா? அவர்தான். இறைவன் வெறுங்கையுடன் நின்றதன் காரணம், ஒரு பக்தனுக்குக் கொடுத்த கொடை.",
     "Remember the name Tondaiman? That is he. The god stood empty-handed because of a gift to a devotee.",
     "Battlefield banner torn and still at dusk, smoke, low angle"),
    ("remember_gift", "நினைவில் வைக்க ஒன்று. பக்தனுக்காகத் தன் ஆயுதங்களையே கொடுத்த கடவுள். இதுதான் கதையின் செய்தி.",
     "Something to remember. A god who gave away his very weapons for a devotee. That is the story's message.",
     "A pair of empty open hands held out, soft temple lamp glow behind"),
    ("honest_note", "நம்புவதா, வேண்டாமா? நான் முடிவு செய்யவில்லை. ஆனால் நேர்மையாகச் சொல்கிறேன்: இந்த இரவுக்கு, சுயாதீனமான வரலாற்றுப் பதிவு எதுவும் நான் காணவில்லை.",
     "Believe it or not? I do not decide. But honestly: I found no independent historical record of this night.",
     "A blank aged parchment under glass in a dim archive, cool tone"),
    ("scholars_echo", "சில அறிஞர்கள், அன்றைய சைவ, வைணவக் கோயில் நிர்வாகங்களுக்கு இடையிலான பதற்றத்தின் எதிரொலியாக இதைப் பார்க்கிறார்கள். [வரலாறு]",
     "Some scholars read it as an echo of the tension between Shaiva and Vaishnava temple authorities of the time.",
     "Two temple towers of different styles facing each other across a river, hazy dusk"),
    ("q3_answer", "ஆக, மூன்றாவது கேள்விக்கு விடை: ஆயுதம் இல்லாதது, ஒரு பக்தனுக்குக் கொடுத்ததால். மீண்டும் கைகளில் வந்தது, ராமானுஜரின் இரவில். இரண்டும் மரபு.",
     "So, the answer to the third question: no weapons because he gave them to a devotee; they returned on Ramanuja's night. Both are tradition.",
     "The idol's hands, now holding conch and discus, in warm lamp light, frontal"),

    # ======== 9: gold, songs, empty chariot ========
    (H, "பொன்னும் பாடலும் வெற்றுத் தேரும்"),
    ("why_gold", "ஆனந்த நிலைய விமானம் ஏன் பொன்னாக மின்னுகிறது?",
     "Why does the Ananda Nilayam vimana gleam gold?",
     "Close-up of gold-plated vimana relief work in strong sun, texture detail"),
    ("krishnadevaraya", "கி.பி. ஆயிரத்து ஐந்நூற்றுப் பதினேழில், கிருஷ்ணதேவராயர் அளித்த தங்கத்தாலும் நகைகளாலும் கூரை பொன் வேயப்பட்டது என்கின்றன வரலாற்று நூல்கள். [வரலாறு]",
     "Histories note that in 1517 CE, with gold and jewels given by Krishnadevaraya, the roof was gilded.",
     "Painterly: Vijayanagara emperor presenting gold and jewels at a temple gate, historical"),
    ("generations_gold", "ஆனால் ஒரே அரசர் அல்ல. பாண்டிய மன்னர் உட்பட பலர் பொன் வேய்ந்தனர், பல நூற்றாண்டுகள் தொடர்ந்தது என்றும் ஒரு தகவல் உண்டு. இது தலைமுறைகளின் கொடை. [வரலாறு]",
     "Not one king alone. One account says several rulers, a Pandya king among them, gilded it over centuries. A gift of generations.",
     "Layered stack of gold leaf sheets being pressed by hand, craftsman, macro"),
    ("more_gifts", "கொடைகள் பொன்னோடு நிற்கவில்லை. கி.பி. ஆயிரத்து நானூற்றுப் பதினேழில், சந்திரகிரியின் மாதவதாசர் திருமாமணி மண்டபத்தைக் கட்டினார் என்றும், ஆயிரத்து ஐந்நூற்று முப்பத்தைந்தில், பெத்த திருமலாசாரியார் குளத்தைப் புதுப்பித்தார் என்றும் பதிவுகள் சொல்கின்றன. [வரலாறு]",
     "Gifts did not stop at gold. Records say Madhavadasa of Chandragiri built the Tirumamani Mandapam in 1417, and Pedda Tirumalacharya renovated the tank in 1535.",
     "Carved stone mandapam pillars in a long perspective row, warm raking light"),
    ("laddu", "எல்லோருக்கும் தெரிந்த நைவேத்தியம், லட்டு. கோயில் அதிகாரிகள், ஆயிரத்து எழுநூற்றுப் பதினைந்தாம் ஆண்டு ஆகஸ்ட் இரண்டாம் நாள் அது தொடங்கியது என்கிறார்கள். அதற்கு முன் வேறு இனிப்பு இருந்தது என்றும் சொல்லப்படுகிறது. [மரபு]",
     "Everyone knows the laddu. Temple officials say it began on the second of August, 1715. It is also said another sweet came before it.",
     "Rows of freshly made laddus on a banana leaf, overhead, warm light"),
    ("outlasts_gold", "ஆனால் பொன்னை விட நிலைத்தது ஒன்று உண்டு. ஒரு பாடல்.",
     "But something has outlasted gold. A song.",
     "An old tambura leaning against a temple pillar at dusk, quiet frame"),
    ("annamacharya", "பதினைந்தாம் நூற்றாண்டில், தாள்ளபாக்கத்து அன்னமாசார்யர் இந்த இறைவனைப் பாடினார். ஆயிரக்கணக்கான பாடல்கள். எண்ணிக்கை நூலுக்கு நூல் மாறுகிறது. [மரபு]",
     "In the fifteenth century Annamacharya of Tallapaka sang to this god. Thousands of songs. The count changes from book to book.",
     "Painterly: a singer-saint seated with cymbals under a tree, devotional art style, golden light"),
    ("copper_plates", "அவை செப்புத் தகடுகளில் பதிக்கப்பட்டன. ஆயிரத்துத் தொள்ளாயிரத்து இருபத்திரண்டில், கோயிலுக்குள் ஒரு அறையில் கண்டெடுக்கப்பட்டன என்று சொல்லப்படுகிறது. [வரலாறு]",
     "They were engraved on copper plates. They are said to have been found in 1922, in a room inside the temple.",
     "Stack of oxidised copper plates with engraved lines in a dim stone room, overhead"),
    ("refused_kings", "அரசர்களைப் புகழ்ந்து பாட மறுத்து, இந்த இறைவனை மட்டுமே பாடினார் என்கிறது ஒரு மரபு. [மரபு]",
     "A tradition says he refused to sing the praises of kings and sang only of this god.",
     "An empty royal court throne seen from behind a pillar, a lone singer's shadow on the floor"),
    ("empty_chariot", "இனி ஒரு விசித்திரம். ஒன்பது நாள் பிரம்மோற்சவம். ஊர்வலத்தின் முன்னால் ஒரு சிறிய தேர் செல்கிறது. அதில் யாருமே இல்லை.",
     "Now an oddity. The nine-day Brahmotsavam. At the head of the procession rolls a small chariot. Nobody is in it.",
     "A small ornate wooden temple car rolling empty down a crowded street, front angle"),
    ("brahma_place", "ஏன்? பிரம்மோற்சவம் என்றால், பிரம்மா நடத்தும் உற்சவம். முதல் உற்சவத்தை அவரே நடத்தினார் என்கிறது மரபு. அந்த வெற்றுத் தேர், அவர் இடம். [மரபு]",
     "Why? Brahmotsavam means the festival conducted by Brahma. Tradition says he conducted the first one. The empty chariot is his place.",
     "Painterly devotional: four-faced Brahma standing beside a festival chariot, evening torchlight"),
    ("samavai_festival", "சாமவையின் கல்வெட்டும் இந்த உற்சவத்தைக் குறிப்பிடுகிறது என்று ஒரு செய்தி உண்டு. அப்படியானால், ஆயிரம் ஆண்டுகளுக்கும் மேல் பழமை. [வரலாறு]",
     "One report says Samavai's inscription also mentions this festival. If so, it is over a thousand years old.",
     "Festival torches and temple procession lights streaming in long exposure at night"),

    # ======== 10: Hathiram ========
    (H, "தாயம் ஆடிய துறவி"),
    ("dice_saint", "இனி மலையின் மிக மனிதத் தன்மையான கதை. ஹாத்திராம் பாவாஜி என்ற துறவி. இறைவனுடனேயே தாயம் ஆடினார் என்கிறது மரபு. [மரபு]",
     "Now the most human story of the hill. A saint named Hathiram Bhavaji. Tradition says he played dice with the god himself.",
     "Painterly: ascetic and a divine figure leaning over a dice board by lamplight"),
    ("game_runs_long", "ஒருநாள் ஆட்டம் நீண்டது. பூஜை நேரம் வந்ததும், இறைவன் அவசரமாகப் புறப்பட்டார். தன் ஆபரணம் ஒன்றை அங்கேயே விட்டுச் சென்றார்.",
     "One day the game ran long. When worship time came, the god hurried off. He left one of his ornaments behind.",
     "Gleaming ornament forgotten beside scattered dice on a woven mat, overhead"),
    ("jailed", "கோயிலில் ஆபரணம் காணவில்லை. துறவியின் இடத்தில் கிடைத்தது. திருடன் என்று சிறையில் அடைத்தனர்.",
     "The ornament was missing at the temple. It was found at the saint's place. They took him for a thief and jailed him.",
     "Iron-barred prison window with a sliver of moonlight, dark stone wall"),
    ("sugarcane", "அரசன் ஒரு சோதனை வைத்தான். சிறையில் குவித்த கரும்பை, ஒரே இரவில் தின்ன வேண்டும். மனிதனால் முடியுமா?",
     "The king set a test: eat the sugarcane heaped in the cell in a single night. Can a man do that?",
     "Mountain of green sugarcane stalks piled in a dim cell, wide angle"),
    ("elephant", "இரவில் ஒரு யானை வந்து அனைத்தையும் தின்றது என்கிறது கதை. இந்தியில் யானை, ஹாத்தி. துறவியின் பெயர் அப்படி வந்தது என்கிறார்கள். [மரபு]",
     "In the night, the story says, an elephant came and ate it all. Elephant is hathi in Hindi. The saint's name came from that, they say.",
     "Elephant trunk curling around sugarcane in lantern light, close crop"),
    ("did_not_beg", "ஒன்றைக் கவனியுங்கள். துறவி யாரிடமும் கெஞ்சவில்லை. கதை அப்படிச் சொல்லவில்லை.",
     "Notice one thing. The saint begged no one. The story does not say he did.",
     "A man sitting calmly cross-legged in a jail cell, face lit by a window slit"),
    ("tradition_only", "இந்தத் துறவி பற்றிய உறுதியான வரலாற்று ஆவணம் எதுவும் நான் காணவில்லை. இது மரபு மட்டுமே. விவரங்கள் மூலத்துக்கு மூலம் மாறுகின்றன.",
     "I could not find firm historical documents about this saint. This is tradition only. Details change from source to source.",
     "Faded handwritten pages scattered on a wooden table, soft grey light"),
    ("so_close", "கடவுளுடன் தாயம் ஆடும் அளவுக்கு நெருக்கம். ஒருவேளை, அதனால்தான் அவர் கடனாளியாகவும் இருக்கத் தயங்கவில்லையோ?",
     "Close enough to play dice with a god. Perhaps that is why he did not mind being a debtor?",
     "Two hands reaching toward the same dice on a carved wooden board, macro"),

    # ======== 11: Q1 answered ========
    (H, "கடன் யாருடையது?"),
    ("back_to_debt", "இப்போது முதல் கேள்விக்கு வருகிறோம். குபேரனிடம் வாங்கிய கடன். கலியுகம் முடியும் வரை வட்டி. அதன் பிறகுதான் அசல். [மரபு]",
     "Now the first question. The loan from Kubera. Interest until the end of the Kali age. The principal only after that.",
     "Old brass scales with gold coins on one pan, dramatic spotlight"),
    ("still_running", "கலியுகம் இன்னும் முடியவில்லை. ஆக, கதையின்படி, அந்தக் கடன் இன்னும் முடியவில்லை.",
     "The Kali age has not ended. So by the story, the debt has not ended.",
     "A long dark road stretching to a far horizon at dusk, no end in sight"),
    ("hundi_belief", "உண்டியலில் விழும் காணிக்கைக்கும் இதற்கும் தொடர்பா? பலர் சொல்கிறார்கள்: பக்தர்களின் காணிக்கை அந்தக் கடனை அடைக்கிறது. [நம்பிக்கை]",
     "Is the money dropped in the hundi linked to this? Many say: the devotees' offerings repay that debt.",
     "A pilgrim's hand releasing coins and a folded note into a hundi slot, close"),
    ("not_official", "இது மிகப் பரவலான நம்பிக்கை. ஆனால் தெளிவாகச் சொல்கிறேன். இது கோயிலின் அதிகாரப்பூர்வப் போதனை என்று நான் எங்கும் காணவில்லை. இது மக்களின் புரிதல்.",
     "A very widespread belief. But let me be clear. I found it nowhere as the temple's official teaching. It is the people's understanding.",
     "A closed rule-book with a blank cover resting on a stone ledge, soft light"),
    ("not_repaying", "அப்படியென்றால், நீங்கள் கொடுப்பது கடன் அடைப்பா? கொடுக்காவிட்டால் இறைவன் சிரமப்படுவாரா? இல்லை. அப்படி யாரும் சொல்லவில்லை. நானும் ஏற்கவில்லை.",
     "Then is what you give a loan repayment? Would the god suffer if you gave nothing? No. No one says so. Nor do I accept it.",
     "A single coin held between two fingers against a dark sky, shallow focus"),
    ("no_promise", "கோயிலின் செல்வம் பற்றிப் பல எண்கள் உலவுகின்றன. நான் சரிபார்க்கவில்லை, அதனால் சொல்லவில்லை. காணிக்கை தந்தால் வேண்டியது கிடைக்கும் என்று யாரும் உறுதி தர முடியாது. இந்தக் கதையும் தரவில்லை.",
     "Many figures circulate about the temple's wealth. I have not verified them, so I give none. No one can promise that an offering will bring what you ask. This story does not promise it either.",
     "Pilgrim's folded hands in shadow, a small lamp between them, tight crop"),
    ("promise_kept", "அப்படியானால், கதையின் உண்மையான செய்தி என்ன? தொகை அல்ல. வாக்குறுதி. கொடுத்த வாக்கை, யுகங்கள் கடந்தும் காக்கும் இறைவன். [விளக்கம்]",
     "Then what is the story's true message? Not the sum. A promise. A god who keeps his word across ages.",
     "Sunrise breaking over the seven-peak ridge, rays through cloud, hopeful wide"),
    ("knows_weight", "இன்னொரு பார்வையும் உண்டு. ஒரு திருமணத்துக்காகக் கடன் வாங்கியவருக்குக் கடனின் எடை தெரியும். கடனோடு வருபவரை அவர் புரிந்துகொள்வார் என்று பலர் உணர்கிறார்கள். [விளக்கம்]",
     "There is another view. One who borrowed for a wedding knows the weight of debt. Many feel he will understand those who come with debt.",
     "Weary pilgrim resting his forehead against a cool stone temple pillar, side view"),

    # ======== 12: practical, circle back, comment prompt ========
    (H, "மலையை விட்டு இறங்கும் முன்"),
    ("no_problem_needed", "இங்கே வருவதற்கு, உங்களுக்கு ஒரு பிரச்சினை இருக்க வேண்டியதில்லை. நன்றி சொல்லவும் வரலாம். பார்க்க மட்டும் வரலாம்.",
     "You need no problem to come here. You may come to give thanks. You may come only to see.",
     "Family with a child walking up temple steps in morning light, from behind"),
    ("official_site", "பயணம் செய்தால், தரிசனப் பதிவு, உடை, நேரம் எல்லாவற்றையும், தேவஸ்தானத்தின் அதிகாரப்பூர்வ இணையதளத்தில் மட்டும் உறுதி செய்யுங்கள். இடைத்தரகர்களை நம்ப வேண்டாம்.",
     "If you travel, confirm darshan booking, dress and timings only on the Devasthanams' official website. Do not trust middlemen.",
     "A hand holding a phone showing a blurred booking page in front of temple gates"),
    ("not_substitute", "கடனும் நோயும் தீர, மருத்துவமும் சட்டமும் நிதி ஆலோசனையும் தேவை. பிரார்த்தனை அவற்றுக்கு மாற்று அல்ல.",
     "For debt and illness you need medical, legal and financial advice. Prayer is not a substitute.",
     "A doctor's stethoscope and a calculator resting on a plain desk, neutral light"),
    ("summit_seconds", "இப்போது தொடக்கத்தில் ஏறிய அந்த மனிதரிடம் திரும்புங்கள். அவர் உச்சியை அடைகிறார். சில நொடிகள்தான் தரிசனம். ஜருகண்டி.",
     "Return to the man who was climbing at the start. He reaches the top. Darshan is only moments. Jarugandi.",
     "Pilgrim's face lit by sanctum lamplight, eyes closed, shallow focus"),
    ("set_down", "ஆனால் பலர் சொல்கிறார்கள், அந்தச் சில நொடிகளில் சுமையை இறக்கி வைத்த உணர்வு கிடைக்கிறது. [நம்பிக்கை]",
     "But many say that in those few moments they feel they have set the burden down.",
     "A sunlit stone courtyard emptying out, one figure walking lightly downhill"),
    ("final_line", "கடனில் இருக்கும் கடவுள். கடனோடு ஏறி வரும் மனிதன். இந்த இருவரையும் இணைக்கும் மலைதான் திருமலை.",
     "A god in debt. A man climbing with debt. The hill that joins the two is Tirumala.",
     "The golden vimana glowing at first light with the climber's tiny silhouette below"),
    ("comment_ask", "உங்கள் திருமலை நினைவு எது? அல்லது, அங்கே செல்ல வேண்டும் என்று உங்களை எண்ணவைத்தது எது? கீழே எழுதுங்கள்.",
     "What is your memory of Tirumala? Or what made you want to go? Write it below.",
     "A single glowing oil lamp on the hill steps at dawn, warm bokeh"),
]

# ---- derive the old-format SCRIPT and VISUAL_NOTES, with unique keys tpNN_slug ----
SCRIPT = []
VISUAL_NOTES = {}
_k = 0
for _it in RAW:
    if _it[0] in (H, INTRO):
        SCRIPT.append(_it)
        continue
    _slug, _ta, _en, _note = _it
    _key = f"tp{_k:02d}_{_slug}"
    SCRIPT.append((_key, _ta, _en))
    VISUAL_NOTES[_key] = _note
    _k += 1


def lines():
    return [i for i in SCRIPT if i[0] not in (H, INTRO)]


def words(t):
    return len(re.sub(r"\[[^\]]*\]", "", t).split())


def cues():
    """Cue dicts for the builder: id, text, en, visual key, tag, chapter; INTRO cue flagged with intro=True."""
    out, ch, k = [], 0, 0
    for item in SCRIPT:
        if item[0] == H:
            ch += 1
            continue
        if item[0] == INTRO:
            out.append({"id": "intro", "intro": True, "note": item[1], "chapter": ch})
            continue
        key, ta, en = item
        m = re.search(r"\s*\[([^\]]+)\]\s*$", ta)
        c = {"id": f"tp{k:02d}", "text": ta[:m.start()].strip() if m else ta, "en": en, "visual": key, "chapter": ch,
             "visual_note": VISUAL_NOTES.get(key, "")}
        if m:
            c["tag"] = TAG.get(m.group(1), m.group(1))
        out.append(c)
        k += 1
    return out


def report():
    per, ch = {}, 0
    for item in SCRIPT:
        if item[0] == H:
            ch += 1
        elif item[0] != INTRO:
            per[ch] = per.get(ch, 0) + words(item[1])
    total = sum(per.values())
    return per, total


def words_before_intro():
    n = 0
    for item in SCRIPT:
        if item[0] == INTRO:
            return n
        if item[0] != H:
            n += words(item[1])
    return n


if __name__ == "__main__":
    per, total = report()
    d = "output/Ascention/tirupati/"
    os.makedirs(d, exist_ok=True)
    ta, en = ["# திருமலை திருப்பதி — narration v2 (Pallavi)", ""], ["# Tirumala Tirupati — English subtitles v2 (line-for-line)", ""]
    for item in SCRIPT:
        if item[0] == H:
            ta += ["", f"## {item[1]}"]
            en += ["", f"## {item[1]}"]
        elif item[0] == INTRO:
            ta.append(f"--- {item[1]} ---")
            en.append(f"--- {item[1]} ---")
        else:
            ta.append(f"[{item[0]}] {item[1]}")
            en.append(f"[{item[0]}] {item[2]}")
    for name, body in (("tp_tamil_script.md", ta), ("tp_english_subtitles.md", en)):
        tmp = d + name + ".new"
        open(tmp, "w", encoding="utf-8").write("\n".join(body) + "\n")
        os.replace(tmp, d + name)
    for n, w in per.items():
        print(n, w)
    print("cues", len(VISUAL_NOTES), "unique keys", len(set(VISUAL_NOTES)))
    print("words before intro", words_before_intro(), "->", round(words_before_intro() / 75.6, 2), "min")
    print("TOTAL", total, "words ->", round(total / 75.6, 1), "min")
