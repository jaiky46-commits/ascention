"""கைவிடப்பட்ட 5 சிவன் கோயில்கள் (Chola temples) -- the story narration, one place for the Tamil line, its picture and
its English subtitle, so the two scripts can never drift apart. Built from the user's fact-checked script
(2026-10-06), told as a story with more curiosity hooks: an open loop on the clue in Udayalur's old name
(v2: no High Court, respectful forms for the kings -- "உறங்குகிறார்"), a "watch and pick your
temple" question answered at the end, a cliffhanger closing every temple, and a comment question mid-video.

Labels: [வரலாறு] inscription/record-backed, [மரபு] tradition, [நம்பிக்கை] local belief (shown on screen).
Pictures are the user's Flow prompts F1-F26 (c5_fNN_*), "b" = a second variation of the same prompt;
c5_split is composed from F1 + F24 by the builder.

    .venv\\Scripts\\python tools\\c5_script.py     -> output/chola-5-temples/chola5_tamil_script.md + _english_subtitles.md
"""
import os

H = "##"
SCRIPT = [
    (H, "COLD OPEN"),
    ("c5_f01_thanjavur", "உலகமே வியக்கும் தஞ்சை பெரிய கோயிலைக் கட்டிய மன்னர். கலிங்கம் முதல் இலங்கை வரை வெற்றிக்கொடி நாட்டிய மாமன்னர்.",
     "The king who built the Thanjavur Big Temple that amazes the world. An emperor whose victories reached from Kalinga to Lanka."),
    ("c5_f01_thanjavur", "ஆனால் அவர் இறுதியாக எங்கே உறங்குகிறார்? இன்றுவரை, இந்தக் கேள்விக்கு யாரிடமும் உறுதியான பதில் இல்லை.",
     "But where does he finally rest? To this day, no one has a certain answer."),
    ("c5_f02_field_lingam", "கும்பகோணத்திற்கு அருகே ஒரு சிறிய கிராமம். ஒரு தோட்டத்தின் நடுவே, மண்ணில் பாதி புதைந்த ஒரு சிவலிங்கம். அதுதான் அந்த மாமன்னரின் நினைவிடம் என்று ஊர் மக்கள் நம்புகிறார்கள். [நம்பிக்கை]",
     "A small village near Kumbakonam. In the middle of a field, a Shiva lingam half buried in the earth. The villagers believe it is the great king's memorial."),
    ("c5_f02_field_lingam", "உண்மையில், அவர் அங்கேதான் உறங்குகிறாரா? அந்த ஊரின் பழைய பெயரிலேயே, ஒரு ரகசியக் குறிப்பு ஒளிந்திருக்கிறது. அது என்ன என்பதை, கதையின் கடைசியில் பார்ப்போம்.",
     "Does he really rest there? A secret clue is hidden in the village's old name. What it is, we'll see at the end of the story."),
    ("c5_f03_hill_temple", "இன்று நாம் ஐந்து சிவன் கோயில்களுக்குப் பயணம் செய்யப் போகிறோம். ஒரு கோயிலைக் கட்டியவர் ஒருவர். அதில் நிலைத்து நிற்பதோ, இன்னொருவரின் பெயர்.",
     "Today we travel to five Shiva temples. One was built by one man, yet another man's name is the one that stayed."),
    ("c5_f03_hill_temple", "ஒரு மன்னர் மூன்று கருவறைகள் கட்டினார். இன்று இரண்டுதான் நிற்கின்றன. ஒரு பேரரசின் தலைநகரமே மண்ணுக்குள் போய்விட்டது.",
     "A king built three shrines; only two stand today. An empire's whole capital vanished into the earth."),
    ("c5_f02_field_lingam", "கடைசி இடம்… அந்தத் தோட்டம். அதுவரை கூடவே வாருங்கள்.",
     "The last place… is that field. Stay with me till then."),

    (H, "WHO ABANDONED THEM?"),
    ("c5_f04_festival", "ஒரு விஷயத்தை முதலிலேயே தெளிவாகச் சொல்லிவிடுகிறேன். இந்தக் கோயில்களை இறைவன் கைவிடவில்லை. நாம்தான் கைவிட்டோம்.",
     "Let me make one thing clear first. God did not abandon these temples. We did."),
    ("c5_f05_empty_hall", "சில கோயில்களில் இன்றும் வழிபாடு நடக்கிறது. சிலவற்றில் வழிபாடே நின்றுவிட்டது. ஆனால் அனைத்திலும் ஒரு ஒற்றுமை உண்டு.",
     "In some, worship still goes on. In others, it has stopped altogether. But they all have one thing in common."),
    ("c5_f05_empty_hall", "ஒருகாலத்தில் மன்னர்கள் தலைவணங்கிய இடங்கள்… இன்று காற்றும் மௌனமும் மட்டுமே வந்துபோகும் இடங்கள்.",
     "Places where kings once bowed their heads… where today only the wind and the silence come and go."),
    ("c5_f03_hill_temple", "சோழர் வரலாறு தொடங்கிய இடத்திலிருந்து, அதன் உச்சம் வரை, கடைசியாக அதன் மிகப்பெரிய மர்மம் வரை… இந்த ஐந்து கோயில்களும் அந்தக் கதையை வரிசையாகச் சொல்கின்றன.",
     "From where Chola history began, to its peak, and finally to its greatest mystery… these five temples tell that story in order."),
    ("c5_f03_hill_temple", "பார்க்கும்போதே யோசியுங்கள். இந்த ஐந்தில், நீங்கள் முதலில் எதற்குச் செல்வீர்கள்? முடிவில் உங்கள் பதிலைக் கேட்கிறேன்.",
     "Think about it as you watch: of these five, which would you visit first? I'll ask for your answer at the end."),

    (H, "TEMPLE 1: NARTHAMALAI"),
    ("c5_f06_narthamalai_aerial", "முதல் கோயில். புதுக்கோட்டைக்கு வடக்கே, சிறிய பாறைக் குன்றுகளின் கூட்டம்… நார்த்தாமலை.",
     "The first temple. North of Pudukkottai, a cluster of small rock hills… Narthamalai."),
    ("c5_f06_narthamalai_aerial", "ஒருகாலத்தில் இங்கு நகரத்தார் என்ற வணிகர்கள் வாழ்ந்தார்கள். அதனால் நகரத்தார் மலை என்ற பெயர், காலப்போக்கில் நார்த்தாமலை ஆனது என்று சொல்லப்படுகிறது. [மரபு]",
     "Merchants called the Nagarathar once lived here, and \"Nagarathar Malai\" is said to have become \"Narthamalai\" over time."),
    ("c5_f07_vijayalaya", "அந்தக் குன்றின் மேல், உயர்ந்த கோபுரம் எதுவும் இல்லாமல், வானத்தை நோக்கித் தனியாக நிற்கிறது ஒரு கற்கோயில். அதன் பெயர்… விஜயாலய சோழீஸ்வரம்.",
     "On that hill, with no tall gopuram, a stone temple stands alone facing the sky. Its name… Vijayalaya Choleeswaram."),
    ("c5_f08_king", "விஜயாலய சோழர் யார் தெரியுமா? ராஜராஜ சோழர், ராஜேந்திர சோழர் என்று நாம் பெருமைப்படும் சோழப் பேரரசு வம்சத்தின் தொடக்கமே அவர்தான்.",
     "Do you know who Vijayalaya was? He began the imperial Chola line we are so proud of: the line of Rajaraja and Rajendra."),
    ("c5_f08_king", "ஏறக்குறைய கி.பி. 850-இல், முத்தரையர்களிடமிருந்து தஞ்சையைக் கைப்பற்றியவர். அங்கிருந்துதான் முழுச் சோழப் பேரரசும் எழுந்தது. [வரலாறு]",
     "Around 850 CE he took Thanjavur from the Mutharaiyars. From there the whole Chola empire rose."),
    ("c5_f09_inscription", "ஆனால் இங்கேதான் ஒரு திருப்பம். இந்தக் கோயிலின் அடிப்பகுதியில் ஒரு கல்வெட்டு இருக்கிறது. அது சொல்வது, முற்றிலும் வேறு கதை.",
     "But here is the twist. There is an inscription at the base of this temple, and it tells a completely different story."),
    ("c5_f09_inscription", "கி.பி. 862-இல், பல்லவ மன்னர் நிருபதுங்கவர்மரின் ஆட்சிக்காலத்தில், முத்தரையர் குலத்தைச் சேர்ந்த சாத்தன் பழியிலி என்பவர், இங்கு சிவனுக்குக் கோயில் அமைத்தார் என்கிறது அந்தக் கல்வெட்டு. [வரலாறு]",
     "It says that in 862 CE, in the reign of the Pallava king Nripatunga, Sattan Paliyili of the Mutharaiyar clan built a temple to Shiva here."),
    ("c5_f08_king", "கவனியுங்கள். சோழர்களால் தோற்கடிக்கப்பட்ட அதே முத்தரையர் குலம்தான், இந்தக் கோயிலின் முதல் கட்டுமானத்தைத் தொடங்கியது. பின்னாளில் கோயில் விரிவுபடுத்தப்பட்டது. பெயரோ, விஜயாலய சோழரின் பெயராக நிலைத்தது.",
     "Notice this: the very Mutharaiyar clan the Cholas defeated began this temple. It was enlarged later, and the name that stayed was Vijayalaya's."),
    ("c5_f07_vijayalaya", "கட்டியவர் ஒருவர். பெயர் நிலைத்தது இன்னொருவருக்கு. முழுக் கோயிலையும் விஜயாலய சோழரே கட்டினாரா என்பதில், இன்றும் ஆய்வாளர்களிடையே வாதம் நடக்கிறது.",
     "One man built it; another man's name stayed. Whether Vijayalaya built the whole temple is still debated by scholars."),
    ("c5_f07b_vijayalaya", "ஆனால் சோழர் கற்கோயில் மரபின் ஆரம்பகாலச் சாட்சிகளில் இதுவும் ஒன்று என்பது உறுதி. இந்த விமானத்தைக் கவனமாகப் பாருங்கள். கீழே சதுரம். மேலே வட்டம்.",
     "But it is certainly one of the earliest witnesses of the Chola stone-temple tradition. Look closely at this vimana: square below, round above."),
    ("c5_f07b_vijayalaya", "சிமெண்ட் இல்லை. கற்களை மட்டுமே அடுக்கி, ஆயிரம் ஆண்டுகளுக்கு முன் இந்த வடிவத்தை எழுப்பியிருக்கிறார்கள்.",
     "No cement. A thousand years ago they raised this shape by stacking stone alone."),
    ("c5_f10_cave", "எதிரே உள்ள பாறையில் குடைந்த குகைக் கோயில்கள் இருக்கின்றன. அவற்றில் ஒன்றில், விஷ்ணுவின் பன்னிரண்டு சிற்பங்கள் வரிசையாக நிற்கின்றன. ஒரே மலையில், சைவமும் வைணவமும் அருகருகே.",
     "In the rock opposite are cave temples, and in one of them twelve sculptures of Vishnu stand in a row. On one hill, Shiva and Vishnu side by side."),
    ("c5_f06_narthamalai_aerial", "இன்று இது பாதுகாக்கப்பட்ட, தொல்லியல் முக்கியத்துவம் வாய்ந்த நினைவுச்சின்னம். ஆனால் சோழப் பேரரசின் தொடக்கத்தைச் சொல்லும் இந்த இடத்திற்கு வருபவர்கள் மிகச் சிலர். மலைமேல் காற்று மட்டுமே துணை.",
     "Today it is a protected monument of archaeological importance. Yet very few come to this place that tells how the Chola empire began. Only the wind keeps it company."),
    ("c5_f07_vijayalaya", "நார்த்தாமலையில் தொடங்கிய சோழர் கதை, ஒரு திருமணத்தால்தான் வளர்ந்தது. அந்தத் திருமணம் நடந்த குடும்பம் கட்டிய கோயில்தான் நம் அடுத்த இடம். பொன்னியின் செல்வன் படித்தவர்களுக்கு, அந்தப் பெயர் நன்றாகத் தெரியும்…",
     "The Chola story that began at Narthamalai grew through a marriage. Our next stop is the temple built by that bride's family. Anyone who has read Ponniyin Selvan knows the name well…"),

    (H, "TEMPLE 2: KEEZHAIYUR"),
    ("c5_f11_twin", "இரண்டாவது கோயில். அரியலூர் மாவட்டம், கீழையூர் என்ற சிறிய ஊர். இங்கே ஒரே மதிலுக்குள், இரட்டைப் பிறவிகள் போல இரண்டு சிவன் கோயில்கள் நிற்கின்றன.",
     "The second temple. Keezhaiyur, a small village in Ariyalur district. Here, inside one wall, two Shiva temples stand like twins."),
    ("c5_f11_twin", "வடக்கே உள்ளது வடவாயில் ஸ்ரீகோயில், சோழீச்சரம். தெற்கே உள்ளது தென்வாயில் ஸ்ரீகோயில், அகத்தீஸ்வரம். இரண்டும் ஒன்பதாம் நூற்றாண்டைச் சேர்ந்தவை. [வரலாறு]",
     "To the north, the Vadavayil Srikoil, Choleecharam. To the south, the Thenvayil Srikoil, Agastheeswaram. Both belong to the ninth century."),
    ("c5_f12_shiva_niche", "இவற்றைக் கட்டியவர்கள் சோழர்கள் அல்ல. அவர்களின் சிற்றரசர்களான பழுவேட்டரையர்கள். குமாரன் கண்டன், குமாரன் மறவன். [வரலாறு]",
     "They were not built by the Cholas, but by their vassal chiefs, the Paluvettaraiyars: Kumaran Kandan and Kumaran Maravan."),
    ("c5_f12_shiva_niche", "பழுவேட்டரையர்… இந்தப் பெயரைக் கேட்டதும், கல்கியின் பொன்னியின் செல்வனில் வரும் பெரிய பழுவேட்டரையர் நினைவுக்கு வரலாம். அந்தக் கதாபாத்திரம், ஒரு நாவலின் படைப்பு.",
     "Paluvettaraiyar… the name may bring to mind the elder Paluvettaraiyar of Kalki's Ponniyin Selvan. That character is a novelist's creation."),
    ("c5_f11b_twin", "ஆனால் அந்தக் குடும்பம் உண்மையானது. அதற்குச் சாட்சி, கல்லில் நிற்கும் இந்தக் கோயில்கள்.",
     "But the family was real, and these temples standing in stone are the proof."),
    ("c5_f12_shiva_niche", "பழுவூரைத் தலைநகராகக் கொண்டு, சோழர்களுக்குக் கீழ் இந்தப் பகுதியை அவர்கள் ஆண்டார்கள். அவர்கள் கேரளப் பகுதியிலிருந்து வந்தவர்களாக இருக்கலாம் என்று சில ஆய்வாளர்கள் கருதுகிறார்கள்.",
     "With Paluvur as their seat, they ruled this region under the Cholas. Some scholars think they may have come from the Kerala region."),
    ("c5_f11b_twin", "இப்போது கவனமாகக் கேளுங்கள். இங்கேதான் இந்தக் கோயிலின் மிகப்பெரிய ரகசியம் இருக்கிறது.",
     "Now listen closely. Here lies this temple's biggest secret."),
    ("c5_f08_king", "சோழ மன்னர் முதலாம் பராந்தக சோழர், பழுவேட்டரையர் குடும்பத்துப் பெண்ணை மணந்தார் என்று சுந்தர சோழரின் அன்பில் செப்பேடுகள் சொல்கின்றன. அவருக்குப் பிறந்தவர், அரிஞ்சய சோழர். [வரலாறு]",
     "Sundara Chola's Anbil copper plates say the Chola king Parantaka I married a woman of the Paluvettaraiyar family. Her son was Arinjaya Chola."),
    ("c5_f11b_twin", "அரிஞ்சய சோழரின் மகன் சுந்தர சோழர். சுந்தர சோழரின் மகன்… ராஜராஜ சோழர்!",
     "Arinjaya's son was Sundara Chola. And Sundara Chola's son… was Rajaraja Chola!"),
    ("c5_f01_thanjavur", "அதாவது, தஞ்சை பெரிய கோயிலைக் கட்டிய ராஜராஜ சோழரின் உடலில் ஓடியது, இந்தப் பழுவேட்டரையர் குடும்பத்தின் இரத்தமும்தான். இவை, அவருடைய கொள்ளுப் பாட்டியின் குடும்பம் கட்டிய கோயில்கள்.",
     "So the blood of this Paluvettaraiyar family ran in Rajaraja, builder of the Thanjavur Big Temple. These temples were built by his great-grandmother's family."),
    ("c5_f12b_shiva_niche", "ஒரே மதிலுக்குள் இரண்டு கருவறைகள். முழுவதும் கல்லால் ஆன, ஆரம்பகாலச் சோழர் கலையின் அழகான சாட்சிகள். இன்று இவை தமிழ்நாடு தொல்லியல் துறையின் பாதுகாப்பில் இருக்கின்றன.",
     "Two sanctums inside one wall, all stone, beautiful witnesses of early Chola art. Today they are protected by the Tamil Nadu Archaeology Department."),
    ("c5_f04_festival", "ராஜராஜ சோழரின் கோயிலுக்குத் தினமும் ஆயிரக்கணக்கானோர் வருகிறார்கள். ஆனால் அவருடைய முன்னோர்களின் இந்தக் கோயிலைத் தேடி வருபவர்கள் மிகச் சிலரே. வீட்டின் முன்வாசலைப் பார்த்துவிட்டு, அதன் வேர்களை மறந்துவிட்டோம்.",
     "Thousands visit Rajaraja's temple every day, but very few seek out this temple of his ancestors. We saw the front door and forgot the roots."),
    ("c5_f11_twin", "அடுத்த கோயில் இன்னும் விசித்திரமானது. ஒரு மன்னர், தனக்கும் தன் இரண்டு மனைவிகளுக்கும் மூன்று கருவறைகளைக் கட்டினார். இன்று அவற்றில் ஒன்று… மாயமாகிவிட்டது.",
     "The next temple is stranger still. A king built three shrines, for himself and his two wives. Today one of them… has vanished."),

    (H, "TEMPLE 3: KODUMBALUR MOOVAR KOIL"),
    ("c5_f13_moovar", "மூன்றாவது கோயில். மூவர் கோயில். பெயரின் பொருள், மூன்று கோயில்கள். ஆனால் இந்தக் காட்சியை எண்ணிப் பாருங்கள். இரண்டு விமானங்கள் மட்டுமே நிற்கின்றன. மூன்றாவது எங்கே?",
     "The third temple: Moovar Koil, meaning \"three temples\". But count what you see. Only two vimanas stand. Where is the third?"),
    ("c5_f13b_moovar", "புதுக்கோட்டையிலிருந்து சுமார் நாற்பது கிலோமீட்டர் தொலைவில், கொடும்பாளூர். இன்று ஒரு சாதாரண கிராமம். ஆனால் ஒருகாலத்தில், கும்பகோணம், காஞ்சி போல இதுவும் ஒரு கோயில் நகரம்.",
     "About forty kilometres from Pudukkottai lies Kodumbalur. Today an ordinary village, it was once a temple town, like Kumbakonam or Kanchi."),
    ("c5_f13b_moovar", "இங்கே நூற்றெட்டுக் கோயில்கள் இருந்திருக்கலாம் என்று சொல்லப்படுகிறது. இன்று முக்கியமாக இரண்டுதான் மிஞ்சியிருக்கின்றன. [மரபு]",
     "It is said there may have been 108 temples here. Today, mainly two remain."),
    ("c5_f14_consecration", "இந்த ஊரை ஆண்டவர்கள், இருக்குவேள் சிற்றரசர்கள். சோழர்களின் நெருங்கிய நட்புக் குடும்பம். பொன்னியின் செல்வனில், கல்கி வானதியைக் கொடும்பாளூர் இளவரசியாகக் காட்டியது, இந்த மண்ணைத்தான்.",
     "The Irukkuvel chiefs ruled this town, a family close to the Cholas. This is the land Kalki had in mind when he made Vanathi a Kodumbalur princess in Ponniyin Selvan."),
    ("c5_f14_consecration", "இங்குள்ள கல்வெட்டு ஒரு மன்னரின் பெயரைச் சொல்கிறது. பூதி விக்ரமகேசரி. விக்ரமகேசரி என்றால், வீரத்தில் சிங்கம். [வரலாறு]",
     "The inscription here names a king: Bhuti Vikramakesari. \"Vikramakesari\" means a lion in valour."),
    ("c5_f14_consecration", "அவர் இங்கே மூன்று கருவறைகளைக் கட்டினார். ஒன்று தன் பெயரில். மற்ற இரண்டு, தன் இரண்டு மனைவிகளான கற்றளிக்கும் வரகுணாவுக்கும். [வரலாறு]",
     "He built three shrines here: one in his own name, the other two for his two wives, Karrali and Varaguna."),
    ("c5_f13_moovar", "ஒரே அளவு. ஒரே வடிவம். ஒரே வரிசை. தன்னையும் தன் மனைவிகளையும், இறைவனின் முன் சமமாக நிறுத்திய ஒரு மன்னர்.",
     "Same size. Same shape. One row. A king who placed himself and his wives as equals before God."),
    ("c5_f15_plinth", "ஆனால் காலம், அவற்றில் ஒன்றை எடுத்துக்கொண்டது. வடக்கே இருந்த கருவறையில் இன்று மிஞ்சியிருப்பது, தாமரை இதழ் வடிவ அடித்தளம் மட்டுமே. மேலே இருந்த விமானம் மறைந்துவிட்டது.",
     "But time took one of them. Of the northern shrine, only a lotus-moulded base remains today. The vimana above it is gone."),
    ("c5_f13_moovar", "மற்ற இரண்டும் ஒருகாலத்தில் இடிந்த நிலையில் இருந்தன. தொல்லியலாளர்கள் அவற்றைக் கல் கல்லாகச் சீரமைத்தார்கள்.",
     "The other two were once in ruins too. Archaeologists restored them, stone by stone."),
    ("c5_f15_plinth", "எந்தக் கருவறை யாருக்கானது? இன்று உறுதியாகச் சொல்ல முடியாது. ஆனால் ஒன்று மட்டும் தெளிவு. அந்த மன்னர் கனவு கண்ட மூன்று கருவறைகளில், இன்று நாம் பார்ப்பது இரண்டு மட்டுமே.",
     "Which shrine was for whom? No one can say for certain today. But one thing is clear: of the three shrines that king dreamed of, we see only two."),
    ("c5_f16_sculpture", "இந்த விமானங்களின் சிற்பங்களைப் பாருங்கள். ஆரம்பகாலச் சோழர் கலையின் மிகச் சிறந்த உதாரணங்களாக இவை கருதப்படுகின்றன. சில தலைமுறைகளுக்குப் பிறகு தஞ்சையில் எழுந்த பெருங்கலையின் வேர்களை, இங்கே பார்க்கலாம்.",
     "Look at the sculptures on these vimanas, counted among the finest of early Chola art. Here you can see the roots of the great art that rose at Thanjavur a few generations later."),
    ("c5_f13b_moovar", "இன்று மூவர் கோயில், வழிபாட்டில் உள்ள கோயிலாக இல்லாமல், இந்தியத் தொல்லியல் துறை பாதுகாக்கும் நினைவுச்சின்னமாக இருக்கிறது. மணிச் சத்தம் இல்லை. கல்லில் நிற்கும் ஒரு மன்னரின் குடும்பம் மட்டுமே.",
     "Today Moovar Koil is not a working temple but a monument protected by the Archaeological Survey of India. No temple bells. Only a king's family, standing in stone."),
    ("c5_f15_plinth", "நீங்கள் அந்த மன்னராக இருந்திருந்தால், உங்கள் நினைவாக எதை விட்டுச் சென்றிருப்பீர்கள்? கமெண்டில் சொல்லுங்கள்.",
     "If you were that king, what would you have left behind to remember you by? Tell us in the comments."),
    ("c5_f17_gk_vimana", "இதுவரை நாம் பார்த்தது, சிற்றரசர்களின் கோயில்கள். அடுத்தது, ஒரு மாமன்னரின் தலைநகரம். கங்கையையே வென்று வந்தவர் கட்டிய நகரம். அந்த நகரம்… எங்கே போனது?",
     "So far we've seen the temples of chieftains. Next, an emperor's capital, built by the man who conquered all the way to the Ganga. Where did that city go?"),

    (H, "TEMPLE 4: GANGAIKONDA CHOLAPURAM"),
    ("c5_f17_gk_vimana", "நான்காவது இடம். ஒரு விஷயத்தை முதலிலேயே சொல்லிவிடுகிறேன். இந்தக் கோயிலில் இன்றும் பூஜை நடக்கிறது. இது யுனெஸ்கோ உலகப் பாரம்பரியச் சின்னமும் கூட. எனவே இங்கே கைவிடப்பட்டது, கோயில் அல்ல.",
     "The fourth place. Let me say it first: worship still happens in this temple, and it is a UNESCO World Heritage site. So what was abandoned here is not the temple."),
    ("c5_f17_gk_vimana", "கைவிடப்பட்டது… ஒரு முழுத் தலைநகரம்.",
     "What was abandoned… is an entire capital."),
    ("c5_f18_army", "ராஜராஜ சோழரின் மகன், முதலாம் ராஜேந்திர சோழர். அவருடைய படைகள், வடக்கே கங்கைக் கரை வரை சென்றன. வெற்றியின் சாட்சியாக, கங்கை நீரைத் தென்னகத்திற்குக் கொண்டு வந்ததாகச் சோழர் செப்பேடுகள் சொல்கின்றன. [வரலாறு]",
     "Rajaraja's son, Rajendra Chola I. His armies marched north to the banks of the Ganga, and Chola copper plates say he brought Ganga water south as a sign of victory."),
    ("c5_f18_army", "அதுமட்டுமல்ல. கடல் கடந்து, கடாரம் வரை கப்பல் படையை அனுப்பியவரும் அவரே. [வரலாறு]",
     "And not only that: he also sent his fleet across the sea, as far as Kadaram."),
    ("c5_f17b_gk_vimana", "அந்த வெற்றியைக் கொண்டாட, அவர் ஒரு புதிய தலைநகரையே கட்டினார். கங்கைகொண்ட சோழபுரம். கங்கையைக் கொண்ட சோழரின் நகரம். அதன் நடுவே, தந்தையின் தஞ்சைக் கோயிலுக்கு இணையான ஒரு பெருங்கோயில்.",
     "To celebrate, he built a whole new capital: Gangaikonda Cholapuram, the city of the Chola who took the Ganga. At its heart, a great temple to rival his father's at Thanjavur."),
    ("c5_f19_lion_well", "கோயில் வளாகத்தில் ஒரு வட்டக் கிணறு இருக்கிறது. அதன் நுழைவாயிலில் ஒரு சிங்கத்தின் உருவம். அதனால் இதற்குச் சிங்கக் கேணி என்று பெயர்.",
     "In the temple complex there is a round well with a lion figure at its entrance, so it is called the Simha Keni, the lion well."),
    ("c5_f19_lion_well", "ராஜேந்திர சோழர் கொண்டு வந்த கங்கை நீரின் ஒரு பகுதியை, இந்தக் கிணற்றில் ஊற்றிப் புனிதப்படுத்தியதாக மரபு கூறுகிறது. [மரபு]",
     "Tradition says part of the Ganga water Rajendra brought was poured into this well to sanctify it."),
    ("c5_f17b_gk_vimana", "விமானத்தைப் பாருங்கள். தஞ்சையின் விமானம் நேராக, கம்பீரமாக எழுகிறது. இங்கே விமானத்தின் ஓரங்கள், மெல்லிய வளைவுடன் உயர்கின்றன.",
     "Look at the vimana. Thanjavur's rises straight and majestic; here the edges climb in a gentle curve."),
    ("c5_f17b_gk_vimana", "தந்தையின் கோயிலைவிட உயரம் குறைவாகக் கட்டினார் மகன். தந்தைக்குக் கொடுத்த மரியாதையா? அப்படிச் சிலர் சொல்வார்கள். ஆனால் அது ஒரு விளக்கம் மட்டுமே, வரலாறு அல்ல.",
     "The son built it lower than his father's temple. Out of respect for his father? Some say so, but that is only an interpretation, not history."),
    ("c5_f20_nandi", "கோயிலின் முன், பெரிய நந்தி இன்றும் இறைவனை நோக்கி அமர்ந்திருக்கிறது. ஆனால் அதைச் சுற்றியிருந்த உலகம், மாறிவிட்டது.",
     "In front of the temple the great Nandi still sits facing the Lord. But the world around it has changed."),
    ("c5_f20_nandi", "சுமார் இருநூற்றைம்பது ஆண்டுகள், இது சோழர்களின் தலைநகரங்களில் ஒன்றாக விளங்கியது. அரண்மனைகள். வீதிகள். சந்தைகள். ஆயிரக்கணக்கான மக்கள். [வரலாறு]",
     "For about 250 years it was one of the Chola capitals. Palaces. Streets. Markets. Thousands of people."),
    ("c5_f21_excavation", "இன்று அவை எங்கே?",
     "Where are they today?"),
    ("c5_f21_excavation", "அருகே உள்ள மாளிகைமேடு என்ற இடத்தில், அகழ்வாராய்ச்சியாளர்கள் அரண்மனையின் செங்கல் அடித்தளங்களையும், கருங்கல் தூண்களின் அடிப்பகுதிகளையும், மண்ணுக்கு அடியிலிருந்து வெளிக்கொண்டு வந்திருக்கிறார்கள். [வரலாறு]",
     "At nearby Maligaimedu, excavators have brought up the palace's brick foundations and the bases of its granite pillars from under the earth."),
    ("c5_f21_excavation", "ஒரு பேரரசின் அரண்மனை… இன்று ஒரு மண்மேடு. சோழர் ஆட்சி மறைந்தபின், நகரமும் மெல்ல மெல்ல மறைந்தது. இன்று அந்தத் தலைநகரம், ஒரு சிறிய கிராமம்.",
     "An empire's palace… today a mound of earth. When Chola rule faded, the city slowly faded too. Today that capital is a small village."),
    ("c5_f17_gk_vimana", "அதன் நடுவே, தொலைந்த நகரத்தைத் தேடுவது போல, தனியாக நிற்கிறது இந்தக் கோயில். நகரம் கைவிட்டது. ஈசன் கைவிடவில்லை.",
     "In its midst this temple stands alone, as if searching for its lost city. The city let go. The Lord did not."),
    ("c5_f01_thanjavur", "கங்கையைக் கொண்ட மகனுக்கு இந்த நிலை என்றால்… அவருடைய தந்தைக்கு? உலகமே வியக்கும் கோயிலைக் கட்டிய ராஜராஜ சோழருக்கு?",
     "If this is the fate of the son who took the Ganga… what of his father? What of Rajaraja, who built the temple the world marvels at?"),
    ("c5_f02_field_lingam", "அந்தக் கேள்விக்கான பதில்… ஒரு தோட்டத்தில் இருக்கலாம்.",
     "The answer to that question… may lie in a field."),

    (H, "TEMPLE 5: UDAYALUR"),
    ("c5_f22_village_road", "ஐந்தாவது இடம். கும்பகோணத்திற்கு அருகே, முடிகொண்டான் ஆற்றின் தென்கரையில், ஒரு சிறிய கிராமம். உடையாளூர்.",
     "The fifth place. Near Kumbakonam, on the south bank of the Mudikondan river, a small village: Udayalur."),
    ("c5_f22_village_road", "சோழர்களின் இரண்டாம் தலைநகராகக் கருதப்படும் பழையாறைக்கு அருகில் இருக்கிறது இந்த ஊர்.",
     "It lies near Pazhaiyarai, considered the Cholas' second capital."),
    ("c5_f23_inscription_wall", "பழைய வரலாற்றுச் சான்றுகளில், இந்த ஊர் ஒரு பெயருடன் தொடர்புபடுத்தப்படுகிறது. சிவபாதசேகர மங்கலம்.",
     "In old historical records, this village is linked with a name: Sivapadasekhara Mangalam."),
    ("c5_f23_inscription_wall", "சிவபாதசேகரன். இந்தப் பெயர் யாருடையது தெரியுமா? சிவனின் திருவடிகளைத் தலைமேல் சூடியவர். இது ராஜராஜ சோழருக்கு வழங்கப்பட்ட புகழ்பெற்ற பட்டம். [வரலாறு]",
     "Sivapadasekhara. Do you know whose name that is? \"The one who wears Shiva's feet upon his head\": a famous title of Rajaraja Chola."),
    ("c5_f23_inscription_wall", "இதுதான், அந்த ஊரின் பெயரில் ஒளிந்திருந்த குறிப்பு. ஆனால் ஒரு பெயர் மட்டுமே, ஒரு மன்னரின் அடக்கத்தை நிரூபித்துவிடாது.",
     "But a name alone does not prove a king's burial."),
    ("c5_f24_lingam_closeup", "இந்த ஊரில் ஒரு தோட்டத்தில் வேலை செய்துகொண்டிருந்தபோது, மண்ணில் ஆழமாகப் புதைந்த ஒரு சிவலிங்கம் கண்டெடுக்கப்பட்டதாக உள்ளூர் மக்கள் சொல்கிறார்கள். [நம்பிக்கை]",
     "Local people say that while working in a field here, they found a Shiva lingam buried deep in the earth."),
    ("c5_f24_lingam_closeup", "இன்று அங்கே, அதை அவருடைய நினைவிடம் என்று குறிக்கும் ஒரு பலகை நிற்கிறது.",
     "Today a signboard there marks it as his memorial."),
    ("c5_f25_pallippadai", "ஒரு லிங்கம் எப்படி ஒரு மன்னரின் நினைவிடமாக இருக்க முடியும்? சோழர் காலத்தில், ஒரு மன்னரோ அரசியோ மறைந்தால், அந்த இடத்தில் சிவலிங்கம் நிறுவிக் கோயில் எழுப்பும் மரபு இருந்தது. அதுதான் பள்ளிப்படை என்று வரலாற்றாளர்கள் கூறுகிறார்கள்.",
     "How can a lingam be a king's memorial? Historians say that in Chola times, when a king or queen died, a lingam was installed and a temple raised on the spot: a pallippadai."),
    ("c5_f25_pallippadai", "அருகிலுள்ள பட்டீஸ்வரத்தில் இருக்கும் பஞ்சவன்மாதேவீஸ்வரம், ராஜராஜ சோழரின் அரசிகளில் ஒருவரான பஞ்சவன்மாதேவிக்காக அமைக்கப்பட்ட பள்ளிப்படைக் கோயில் என்று, தமிழ்நாடு தொல்லியல் துறை வெளியீடு குறிப்பிடுகிறது. [வரலாறு]",
     "A Tamil Nadu Archaeology Department publication notes that the Panchavan Madeviswaram at nearby Patteeswaram is a pallippadai temple built for Panchavan Madevi, one of Rajaraja's queens."),
    ("c5_f25_pallippadai", "இன்னொரு ஆச்சரியம். ராஜராஜ சோழரே, தன் தாத்தா அரிஞ்சய சோழருக்காக, மேல்பாடியில் அரிஞ்சிகை ஈஸ்வரம் என்ற பள்ளிப்படைக் கோயிலை எழுப்பினார் என்று கல்வெட்டுகள் சொல்கின்றன. [வரலாறு]",
     "Another surprise: inscriptions say Rajaraja himself raised a pallippadai temple, the Arinjigai Isvaram at Melpadi, for his grandfather Arinjaya."),
    ("c5_f25_pallippadai", "தன் தாத்தாவுக்கு நினைவுக் கோயில் கட்டியவர். அவருக்கு நினைவுக் கோயில் எங்கே?",
     "He built a memorial temple for his grandfather. So where is his own?"),
    ("c5_f02_field_lingam", "அரசியின் நினைவிடம் அருகிலேயே என்றால், மன்னரின் நினைவிடமும் இங்கேதான் இருக்கும் என்று கிராம மக்கள் நம்புகிறார்கள். [நம்பிக்கை]",
     "If the queen's memorial is so close, the villagers believe, the king's must be here too."),
    ("c5_f24_lingam_closeup", "இந்த இடத்தைச் சுற்றி, நிலத்தடி ரேடார் கருவியால் ஆய்வும் நடந்தது. மண்ணுக்கு அடியில், என்ன இருந்தது?",
     "The ground around this spot was even surveyed with ground-penetrating radar. What lay beneath the soil?"),
    ("c5_f24_lingam_closeup", "இதுவரை, ராஜராஜ சோழர் இங்குதான் அடக்கம் செய்யப்பட்டார் என்பதை உறுதிப்படுத்தும் நேரடிச் சான்று எதுவும் கிடைக்கவில்லை.",
     "So far, no direct evidence has been found to confirm that Rajaraja Chola was laid to rest here."),
    ("c5_f23_inscription_wall", "இலக்கியக் குறிப்புகளும், ஊரின் பழைய பெயரும், மக்களின் நம்பிக்கையும்தான், இன்று இந்தக் கதையைத் தாங்கி நிற்கின்றன.",
     "Literary references, the village's old name and people's faith are what carry this story today."),
    ("c5_f01_thanjavur", "சில ஆய்வாளர்கள், அவருடைய நினைவிடம் தஞ்சையிலேயே இருந்திருக்கலாம் என்றும் வாதிடுகிறார்கள். கேள்வி, இன்னும் திறந்தே இருக்கிறது.",
     "Some scholars argue his memorial may have been in Thanjavur itself. The question is still open."),
    ("c5_split", "இந்த இரண்டு காட்சிகளையும் ஒரே நேரத்தில் பாருங்கள். ஒரு பக்கம், ஆயிரம் ஆண்டுகளாக வானத்தைத் தொடும் விமானம். மறுபக்கம், ஒரு தோட்டத்தின் நடுவே, மண்ணில் பாதி புதைந்த ஒரு லிங்கம்.",
     "Look at these two together. On one side, a vimana touching the sky for a thousand years. On the other, a lingam half buried in the middle of a field."),
    ("c5_f24_lingam_closeup", "அந்த லிங்கத்தின் கீழ் அவர் உறங்குகிறாரா? நமக்குத் தெரியாது. ஆனால் ஒன்று மட்டும் நிச்சயம்.",
     "Does he sleep beneath that lingam? We do not know. But one thing is certain."),
    ("c5_f02_field_lingam", "வாழ்நாள் முழுவதும் சிவனுக்காகக் கோயில்கள் கட்டிய சிவபாதசேகரரான ராஜராஜ சோழரின் நினைவு, இன்றும் மக்கள் மனதில், ஒரு சிவலிங்கத்தோடுதான் பிணைந்திருக்கிறது.",
     "The memory of Sivapadasekhara, who built temples to Shiva all his life, is still bound, in people's hearts, to a Shiva lingam."),

    (H, "CLOSING"),
    ("c5_f07_vijayalaya", "மலைமேல் தனியாக நிற்கும் விஜயாலய சோழரின் கோயில்.",
     "Vijayalaya's temple, alone on its hill."),
    ("c5_f11_twin", "ராஜராஜ சோழரின் முன்னோர் கட்டிய இரட்டைக் கோயில்.",
     "The twin temples built by Rajaraja's ancestors."),
    ("c5_f13_moovar", "மூன்றில் ஒன்றை இழந்த மூவர் கோயில்.",
     "Moovar Koil, which lost one of its three."),
    ("c5_f17_gk_vimana", "நகரத்தை இழந்த கங்கைகொண்ட சோழபுரம்.",
     "Gangaikonda Cholapuram, which lost its city."),
    ("c5_f24_lingam_closeup", "மண்ணில் புதைந்த உடையாளூர் லிங்கம்.",
     "The Udayalur lingam, buried in the earth."),
    ("c5_f26_delta_sunset", "இவை கல்லால் ஆன வரலாற்றுப் புத்தகங்கள். நாம் படிக்காவிட்டால், அவை மீண்டும் மண்ணுக்குள் போய்விடும்.",
     "These are history books made of stone. If we don't read them, they will go back into the earth."),
    ("c5_f26_delta_sunset", "இந்த இடங்களுக்குச் சென்றால், மரியாதையோடு செல்லுங்கள். சிற்பங்களைத் தொடாதீர்கள். ஒரு விளக்கு ஏற்றும் அளவுக்கு அன்பு காட்டினாலே போதும்.",
     "If you visit these places, go with respect. Don't touch the sculptures. Show enough love to light a lamp; that is enough."),
    ("c5_f03_hill_temple", "இப்போது உங்கள் பதில். இந்த ஐந்தில், நீங்கள் முதலில் செல்ல விரும்புவது எந்தக் கோயில்? உங்கள் ஊரில் இப்படி மறக்கப்பட்ட கோயில் இருந்தால், அதன் பெயரையும் கமெண்டில் எழுதுங்கள். அடுத்த வீடியோ அதுவாகவும் இருக்கலாம்.",
     "Now your answer: of these five, which temple would you visit first? And if there's a forgotten temple like this in your town, write its name in the comments. The next video could be about it."),
    ("c5_f26_delta_sunset", "தென்னாடுடைய சிவனே போற்றி! எந்நாட்டவர்க்கும் இறைவா போற்றி!",
     "Praise to Shiva, Lord of the southern land! Praise to the Lord of every land!"),
    ("c5_f26_delta_sunset", "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.",
     "For more temple histories, fascinating facts and truths… subscribe to our channel! Every temple has a story."),
]

DIR = "output/chola-5-temples/"


def write():
    ta = ["# கைவிடப்பட்ட 5 சிவன் கோயில்கள் — story narration (formal Tamil, Pallavi)",
          "**Ascension – The Sacred Journey** | Long video | from the user's fact-checked script (2026-10-06)",
          "Labels at line end: [வரலாறு] record-backed, [மரபு] tradition, [நம்பிக்கை] local belief. Generated by tools/c5_script.py.", ""]
    en = ["# Five forgotten Shiva temples – English subtitles (line-for-line)", ""]
    n = 0
    for item in SCRIPT:
        if item[0] == H:
            n += 1
            ta += ["", f"## SCENE {n}: {item[1]}"]
            en += ["", f"## SCENE {n}: {item[1]}"]
        else:
            img, t, e = item
            ta.append(f"[படம்: {img}] {t}")
            en.append(f"[image: {img}] {e}")
    os.makedirs(DIR, exist_ok=True)
    open(DIR + "chola5_tamil_script.md", "w", encoding="utf-8").write("\n".join(ta) + "\n")
    open(DIR + "chola5_english_subtitles.md", "w", encoding="utf-8").write("\n".join(en) + "\n")
    import re
    lines = [i for i in SCRIPT if i[0] != H]
    print(n, "scenes,", len(lines), "lines,", sum(len(re.sub(r"\[[^\]]*\]", "", t).split()) for _, t, _ in lines), "words")


if __name__ == "__main__":
    write()
