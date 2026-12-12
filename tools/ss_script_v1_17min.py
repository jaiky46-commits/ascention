"""கந்த சஷ்டி (Skanda Sashti) story narration: Tamil line, picture and English subtitle in one list, so the scripts
never drift apart. Seasonal pillar video (user 2026-10-06), told as a curious story: an open secret in the first minute
(why Murugan did not destroy the asura) answered after the battle, a "why six?" thread, a comment question mid-video.
Respectful forms for Murugan (முருகப்பெருமான் / அவர்). Labels: [மரபு] tradition (Kanda Puranam and temple lore),
[நம்பிக்கை] devotees' belief, [வரலாறு] literary or historical record.

    .venv\\Scripts\\python tools\\ss_script.py   -> output/skanda-sashti/ss_tamil_script.md + ss_english_subtitles.md
"""
import os
import re

H = "##"
SCRIPT = [
    (H, "COLD OPEN"),
    ("ss_f01_shore_crowd", "ஒவ்வொரு ஆண்டும் ஐப்பசி மாதம், ஒரு குறிப்பிட்ட மாலை நேரத்தில், திருச்செந்தூர் கடற்கரையில் லட்சக்கணக்கான பக்தர்கள் கூடுகிறார்கள்.",
     "Every year in the month of Aippasi, on one particular evening, hundreds of thousands of devotees gather on the shore at Thiruchendur."),
    ("ss_f01_shore_crowd", "அவர்கள் கண் முன்னே ஒரு போர் நடக்கிறது. ஆனால் அது ஆயுதங்களின் போர் அல்ல. தலைமுறை தலைமுறையாகச் சொல்லப்படும் ஒரு கதையின் மறு நிகழ்வு.",
     "Before their eyes a battle takes place. Not a battle of weapons, but the retelling of a story handed down for generations."),
    ("ss_f15_murugan_peacock", "அந்தப் போரின் முடிவில், முருகப்பெருமான் அந்த அசுரனை முற்றிலும் அழிக்கவில்லை. மாறாக, அவனை எப்போதும் தன் அருகிலேயே வைத்துக்கொண்டார்.",
     "At the end of that battle, Lord Murugan did not wipe the asura out. Instead, he kept him by his side forever."),
    ("ss_f15_murugan_peacock", "எப்படி? இன்றும் ஒவ்வொரு முருகன் கோயிலிலும் அந்த ரகசியம் நம் கண் முன்னே இருக்கிறது. ஆனால் பலர் அதைக் கவனிப்பதில்லை.",
     "How? That secret is right before our eyes in every Murugan temple even today. But most of us never notice it."),
    ("ss_f02_six_lamps", "இன்னொரு கேள்வி. கந்த சஷ்டி விரதம் ஏன் சரியாக ஆறு நாட்கள்? ஆறு முகங்கள். ஆறு படைவீடுகள். ஆறு நாட்கள். இந்த ஆறு என்ற எண்ணுக்குப் பின்னால் ஒரு கதை இருக்கிறது.",
     "One more question: why is the Skanda Sashti fast exactly six days? Six faces. Six abodes. Six days. There is a story behind this number six."),
    ("ss_f02_six_lamps", "இன்று, கந்த சஷ்டியின் முழுக் கதையைப் பார்க்கப் போகிறோம். அந்த ரகசியத்துக்கான பதில், போர் முடிந்ததும் வருகிறது. கடைசி வரை கூடவே வாருங்கள்.",
     "Today we'll see the whole story of Skanda Sashti. The answer to that secret comes when the battle ends. Stay with me till the end."),

    (H, "THE TAMIL GOD"),
    ("ss_f34_kurinji_hills", "கதைக்குள் போவதற்கு முன், ஒரு கேள்வி. முருகனை ஏன் தமிழ்க் கடவுள் என்று அழைக்கிறோம்?",
     "Before the story, a question: why do we call Murugan the Tamil god?"),
    ("ss_f34_kurinji_hills", "தமிழின் மிகப் பழமையான இலக்கண நூலான தொல்காப்பியம், மலையும் மலை சார்ந்த இடமுமான குறிஞ்சி நிலத்தின் தெய்வமாக, சேயோனைக் குறிப்பிடுகிறது. சேயோன் என்றால் சிவந்தவன். அது முருகனே என்று அறிஞர்கள் கருதுகிறார்கள். [வரலாறு]",
     "Tolkappiyam, the oldest Tamil grammar, names Seyon as the god of Kurinji, the land of hills. Seyon means the red one, and scholars identify him with Murugan."),
    ("ss_f34_kurinji_hills", "அதனால்தான் முருகன் கோயில்கள் பெரும்பாலும் மலைகள் மேல். \"குன்று தோறாடும் குமரன்\" என்று பக்தர்கள் போற்றுகிறார்கள்.",
     "That is why Murugan's temples are mostly on hills. Devotees praise him as Kumaran who dances on every hill."),
    ("ss_f34_kurinji_hills", "முருகு என்ற சொல்லுக்கே அழகு, இளமை, மணம் என்று பொருள். என்றும் இளமையாக, அழகாக இருப்பவர், முருகன்.",
     "The very word murugu means beauty, youth and fragrance. Murugan is the one forever young and beautiful."),
    ("ss_f35_nakkeerar", "சங்க காலப் புலவர் நக்கீரர், திருமுருகாற்றுப்படை என்ற நூலில், முருகனின் படைவீடுகளுக்கு வழிகாட்டிப் பாடினார். பத்துப்பாட்டு நூல்களில் முதலாவது அதுதான். [வரலாறு]",
     "The Sangam poet Nakkeerar sang the Thirumurugatrupadai as a guide to Murugan's abodes. It is the first of the Pathuppattu, the Ten Idylls."),
    ("ss_f35_nakkeerar", "பல நூற்றாண்டுகள் கழித்து, அருணகிரிநாதர் தன் திருப்புகழில், ஆயிரக்கணக்கான பாடல்களால் முருகனைப் பாடினார். தமிழும் முருகனும், பிரிக்க முடியாதவர்கள். [வரலாறு]",
     "Centuries later, Arunagirinathar sang of Murugan in thousands of songs in his Thiruppugazh. Tamil and Murugan cannot be separated."),
    ("ss_f35_nakkeerar", "வடநாட்டில் அவர் ஸ்கந்தன், கார்த்திகேயன். காளிதாசரின் குமாரசம்பவம் என்ற காவியமே, குமாரனின் பிறப்பைப் பற்றியதுதான். [வரலாறு]",
     "In the north he is Skanda and Kartikeya. Kalidasa's epic Kumarasambhavam is itself about the birth of Kumara."),
    (H, "SURAPADMAN"),
    ("ss_f03_asura_throne", "இந்தக் கதை, கச்சியப்ப சிவாச்சாரியார் தமிழில் பாடிய கந்த புராணத்தில் விரிவாகச் சொல்லப்படுகிறது. [மரபு]",
     "This story is told in detail in the Kanda Puranam, sung in Tamil by Kachiyappa Sivachariyar."),
    ("ss_f03_asura_throne", "காசிப முனிவருக்கும் மாயைக்கும் பிறந்தவர்கள் சூரபத்மனும் அவன் சகோதரர்களும் என்கிறது கந்த புராணம். அசுர குரு சுக்ராச்சாரியார் அவர்களுக்கு வழிகாட்டினார். [மரபு]",
     "The Kanda Puranam says Surapadman and his brothers were born to the sage Kashyapa and Maya, and were guided by Shukracharya, the guru of the asuras."),
    ("ss_f03_asura_throne", "சூரபத்மன் என்ற அசுரன். அவனுடைய சகோதரர்கள், சிங்கமுகாசுரனும் தாரகாசுரனும். கடுந்தவம் செய்து, பெரும் வரங்களைப் பெற்றான் சூரபத்மன் என்கிறது புராணம்.",
     "An asura named Surapadman, with his brothers Simhamukhasura and Tharakasura. The Puranam says Surapadman won great boons through fierce penance."),
    ("ss_f03_asura_throne", "ஆயிரத்தெட்டு அண்டங்களை, நூற்றெட்டு யுகங்கள் ஆளும் வரம். சிவனின் சக்தியைத் தவிர, வேறு எதனாலும் அழிவில்லை என்ற வரம். அப்படிச் சொல்கிறது புராணம். [மரபு]",
     "A boon to rule 1,008 worlds for 108 ages, and to be destroyed by nothing but Shiva's own power: so says the Puranam."),
    ("ss_f03_asura_throne", "கடலின் நடுவே, வீரமகேந்திரபுரம் என்ற பெரும் நகரத்தை அமைத்து, ஆயிரக்கணக்கான உலகங்களை ஆண்டான் என்று கதை சொல்கிறது.",
     "The story says he built a great city, Veeramahendrapuram, in the middle of the sea, and ruled over thousands of worlds."),
    ("ss_f04_devas_flee", "வரம் கிடைத்ததும், ஆணவம் வளர்ந்தது. தேவர்களைத் துன்புறுத்தினான். இந்திரனின் மகன் ஜெயந்தனையே சிறையில் அடைத்தான்.",
     "With the boons came arrogance. He tormented the devas, and imprisoned even Indra's son, Jayanthan."),
    ("ss_f04_devas_flee", "மூவுலகும் அவன் பெயரைக் கேட்டாலே நடுங்கியது. தேவர்கள் அனைவரும் சிவபெருமானிடம் சரணடைந்தார்கள். அவனை வெல்ல, சிவனின் சக்தியிலிருந்தே ஒருவர் தோன்ற வேண்டும்.",
     "The three worlds trembled at his name. The devas surrendered to Lord Shiva. To defeat him, one had to come forth from Shiva's own power."),
    ("ss_f26_kamadahanam", "ஆனால் அப்போது சிவபெருமான் ஆழ்ந்த யோகத்தில் இருந்தார். அந்த யோகத்தைக் கலைக்க, தேவர்கள் காமதேவனான மன்மதனை அனுப்பினார்கள். [மரபு]",
     "But Lord Shiva was then in deep yoga. To break it, the devas sent Manmatha, the god of desire."),
    ("ss_f26_kamadahanam", "மன்மதன் மலர்க்கணை எய்தான். யோகம் கலைந்த சிவபெருமான் நெற்றிக்கண்ணைத் திறக்க, மன்மதன் எரிந்து சாம்பலானான். இதுதான் காமதகனம். [மரபு]",
     "Manmatha shot his flower arrow. Shiva, roused from yoga, opened his third eye, and Manmatha was burnt to ash. This is the Kamadahanam."),
    ("ss_f26_kamadahanam", "மயிலாடுதுறை அருகே உள்ள திருக்குறுக்கை வீரட்டேஸ்வரர் கோயில், அந்த நிகழ்வு நடந்த இடமாக மரபில் போற்றப்படுகிறது. [மரபு]",
     "The Veerattaneswarar temple at Thirukkurukkai near Mayiladuthurai is honoured in tradition as the place where this happened."),

    (H, "THE BIRTH OF ARUMUGAN"),
    ("ss_f05_six_sparks", "சிவபெருமான் தன் நெற்றிக்கண்ணைத் திறந்தார். அதிலிருந்து ஆறு தீப்பொறிகள் வெளிப்பட்டன என்கிறது புராணம். [மரபு]",
     "Lord Shiva opened his third eye, and the Puranam says six sparks of fire came forth."),
    ("ss_f05_six_sparks", "அந்தத் தீப்பொறிகளின் வெப்பத்தை யாராலும் தாங்க முடியவில்லை. வாயுவும் அக்னியும் அவற்றைச் சுமந்து சென்று, கங்கையில் சேர்த்தார்கள். கங்கை அவற்றைச் சரவணப் பொய்கையில் சேர்த்தாள்.",
     "No one could bear their heat. Vayu and Agni carried them to the Ganga, and the Ganga brought them to the Saravana pond."),
    ("ss_f06_saravana_lotus", "அந்தத் தாமரைக் குளத்தில், ஆறு தாமரை மலர்களில், ஆறு அழகிய குழந்தைகள் தோன்றின. அவர்களை ஆறு கார்த்திகைப் பெண்கள் பாலூட்டி வளர்த்தார்கள்.",
     "In that lotus pond, six beautiful children appeared on six lotus flowers, and six Karthigai maidens nursed and raised them."),
    ("ss_f27_pleiades", "அந்த ஆறு கார்த்திகைப் பெண்களே, வானில் கார்த்திகை நட்சத்திரக் கூட்டமாக ஒளிர்கிறார்கள் என்பது மரபு. அதனால்தான், கார்த்திகை நட்சத்திரம் முருகனுக்கு உகந்த நாள். [மரபு]",
     "Tradition says those six Karthigai maidens shine in the sky as the Karthigai star cluster, the Pleiades. That is why the Karthigai star day is dear to Murugan."),
    ("ss_f06_saravana_lotus", "அதனால்தான் முருகனுக்கு, கார்த்திகேயன் என்று பெயர். சரவணப் பொய்கையில் தோன்றியதால், சரவணன்.",
     "That is why Murugan is called Karthikeyan, and, because he appeared in the Saravana pond, Saravanan."),
    ("ss_f07_parvati_embrace", "பார்வதி தேவி அந்த ஆறு குழந்தைகளையும் ஒன்றாக அணைத்தபோது, ஆறும் ஒன்றாகி, ஆறு முகங்களும் பன்னிரண்டு கரங்களும் கொண்ட ஒரே திருவுருவமாக மாறியது. ஆறுமுகன். [மரபு]",
     "When Goddess Parvati embraced all six together, the six became one: a single form with six faces and twelve arms. Arumugan."),
    ("ss_f38_navaveerar", "அதே நேரத்தில், பார்வதி தேவியின் சிலம்பிலிருந்து சிதறிய நவரத்தினங்களிலிருந்து, ஒன்பது வீரர்கள் தோன்றினார்கள் என்கிறது கந்த புராணம். நவவீரர்கள். அவர்களில் முதன்மையானவர், வீரபாகு. [மரபு]",
     "At the same time, the Kanda Puranam says, nine heroes arose from the nine gems scattered from Parvati's anklet: the Navaveerar, chief among them Veerabahu."),
    ("ss_f02_six_lamps", "நினைவிருக்கிறதா அந்தக் கேள்வி? ஆறு முகங்கள், ஆறு நாள் விரதம், ஆறு படைவீடுகள். ஆறு என்ற எண் முருகனோடு இணைந்ததன் தொடக்கம், இங்கேதான்.",
     "Remember that question? Six faces, a six-day fast, six abodes. This is where the number six became bound to Murugan."),
    ("ss_f02_six_lamps", "இன்னும் ஒன்று. முருகனின் மந்திரமான சரவணபவ. ச, ர, வ, ண, ப, வ. அதிலும் ஆறு எழுத்துகள். அதனால்தான் அதற்கு ஷடாக்ஷர மந்திரம் என்று பெயர்.",
     "One more: Murugan's mantra, Saravanabhava. Sa, ra, va, na, bha, va. Six syllables again. That is why it is called the Shadakshara, the six-syllable mantra."),

    (H, "THE VEL"),
    ("ss_f08_vel_sakti", "போருக்குச் செல்லும் மகனுக்கு, அன்னை பார்வதி தேவி தன் சக்தியையே ஒரு வேலாக வழங்கினார். அதுதான் சக்திவேல். [மரபு]",
     "To her son going to war, Mother Parvati gave her own power as a spear: the Sakthi Vel."),
    ("ss_f09_sikkal_vel", "நாகப்பட்டினம் அருகே உள்ள சிக்கல் சிங்காரவேலர் கோயிலில்தான், முருகப்பெருமான் அன்னையிடமிருந்து வேல் வாங்கினார் என்று கோயில் மரபு சொல்கிறது. [மரபு]",
     "Temple tradition says it was at the Sikkal Singaravelar temple near Nagapattinam that Lord Murugan received the Vel from his mother."),
    ("ss_f09_sikkal_vel", "ஒவ்வொரு கந்த சஷ்டியின்போதும், வேல் வாங்கும் நிகழ்வில், அங்குள்ள முருகனின் திருமேனியில் வியர்வை துளிர்ப்பதாகப் பக்தர்கள் நம்புகிறார்கள். [நம்பிக்கை]",
     "Devotees believe that every Skanda Sashti, during the receiving of the Vel, drops of sweat appear on Murugan's sacred image there."),
    ("ss_f08_vel_sakti", "வேல் என்பது வெறும் ஆயுதம் அல்ல. அறியாமையை அறுக்கும் ஞானத்தின் அடையாளம் என்று பெரியோர்கள் விளக்குகிறார்கள். அதனால்தான், வேலுக்கே வழிபாடு நடக்கிறது.",
     "The Vel is not merely a weapon. Elders explain it as the symbol of wisdom that cuts through ignorance. That is why the Vel itself is worshipped."),
    ("ss_f10_punugu_rock", "முதல் படைவீடான திருப்பரங்குன்றத்தில், அபிஷேகம் வேலுக்கே நடக்கிறது. பாறையில் செதுக்கப்பட்ட முருகப்பெருமானுக்கோ, மணம் கமழும் புனுகு சாத்தப்படுகிறது. [மரபு]",
     "At Thiruparankundram, the first abode, the abhishekam is done to the Vel, while the Murugan carved into the rock is anointed with fragrant punugu."),

    (H, "THE ENVOY AND THE CAMP"),
    ("ss_f11_veerabahu", "போருக்கு முன், முருகப்பெருமான் தன் படைத்தலைவர் வீரபாகுவைத் தூதனுப்பினார். தேவர்களை விடுவித்தால், போர் வேண்டாம். [மரபு]",
     "Before the war, Lord Murugan sent his commander Veerabahu as an envoy: free the devas, and there will be no war."),
    ("ss_f11_veerabahu", "ஆனால் சூரபத்மன் மறுத்தான். அமைதிக்கான கதவு மூடப்பட்டது.",
     "But Surapadman refused. The door to peace was shut."),
    ("ss_f11_veerabahu", "கடலைக் கடந்து, வீரமகேந்திரபுரத்துக்குள் தனியாக நுழைந்து, சூரனின் சபையில் நின்று பேசினார் வீரபாகு என்கிறது கதை. ஆனால் ஆணவம், அறிவுரையைக் கேட்கவில்லை. [மரபு]",
     "The story says Veerabahu crossed the sea, entered Veeramahendrapuram alone and spoke in Sura's court. But arrogance would not hear advice."),
    ("ss_f12_army_shore", "முருகப்பெருமான் தன் படையுடன் தெற்கே வந்து, கடற்கரையில் பாசறை அமைத்தார். அந்த இடம்தான் இன்றைய திருச்செந்தூர் என்று மரபு சொல்கிறது. [மரபு]",
     "Lord Murugan came south with his army and made camp on the seashore. Tradition says that place is today's Thiruchendur."),
    ("ss_f12_army_shore", "ஆறுபடைவீடுகளில், கடற்கரையில் அமைந்த ஒரே படைவீடு இதுதான். நக்கீரரின் திருமுருகாற்றுப்படையில், திருச்சீரலைவாய் என்று பாடப்பட்ட இடம் இது. [வரலாறு]",
     "Of the six abodes, it is the only one on the seashore. It is the place sung as Thiruchiralaivai in Nakkeerar's Thirumurugatrupadai."),
    ("ss_f36_panneer_leaf", "திருச்செந்தூரின் இன்னொரு சிறப்பு, பன்னீர் இலையில் வழங்கப்படும் விபூதிப் பிரசாதம். அந்த இலையில் உள்ள பன்னிரண்டு நரம்புகள், முருகனின் பன்னிரண்டு கரங்கள் என்று பக்தர்கள் சொல்வார்கள். [நம்பிக்கை]",
     "Another Thiruchendur speciality is the vibhuti prasadam given in a panneer leaf. Devotees say the leaf's twelve veins are Murugan's twelve hands."),
    ("ss_f36_panneer_leaf", "ஆதிசங்கரர் திருச்செந்தூர் வந்து, சுப்பிரமணிய புஜங்கம் என்ற துதியைப் பாடியதாகவும், இங்கே அவருடைய உடல்நோய் நீங்கியதாகவும் மரபு சொல்கிறது. [மரபு]",
     "Tradition says Adi Sankara came to Thiruchendur, sang the Subrahmanya Bhujangam, and was healed of his illness here."),
    ("ss_f13_nazhi_well", "படை வீரர்களின் தாகம் தீர்க்க, முருகப்பெருமான் தன் வேலால் நிலத்தில் ஒரு நீரூற்றை உண்டாக்கினார் என்று கதை சொல்கிறது. அதுதான் நாழிக்கிணறு. [மரபு]",
     "The story says that to quench his soldiers' thirst, Lord Murugan opened a spring in the ground with his Vel: the Nazhi Kinaru well."),
    ("ss_f13_nazhi_well", "கடலுக்கு மிக அருகிலேயே இருந்தும், அந்தக் கிணற்றில் நன்னீர் கிடைப்பதாகப் பக்தர்கள் சொல்கிறார்கள். கடலில் நீராடிய பின், இங்கே நீராடுவது வழக்கம். [நம்பிக்கை]",
     "Though it lies right beside the sea, devotees say its water is fresh. After bathing in the sea, it is the custom to bathe here."),

    (H, "THE SIX-DAY WAR"),
    ("ss_f14_battle", "ஆறு நாட்கள் போர் நடந்தது என்கிறது மரபு. முதலில், கிரௌஞ்ச மலையில் ஒளிந்திருந்த தாரகாசுரன், மலையோடு சேர்த்து வேலால் வீழ்ந்தான். [மரபு]",
     "Tradition says the war lasted six days. First Tharakasura, who hid inside the Krauncha mountain, fell to the Vel, mountain and all."),
    ("ss_f14_battle", "பிறகு, ஆயிரம் தலைகள் கொண்டவன் என்று சொல்லப்படும் சிங்கமுகாசுரன் வீழ்ந்தான்.",
     "Then fell Simhamukhasura, who is said to have had a thousand heads."),
    ("ss_f14_battle", "சூரனின் மகன் பானுகோபன் உட்பட, பல அசுர வீரர்கள் ஒவ்வொருவராக வீழ்ந்தார்கள். போர்க்களத்தில் சூரன் தனித்து நின்றான். [மரபு]",
     "Many asura warriors fell one by one, Sura's son Banugopan among them. Sura stood alone on the battlefield."),
    ("ss_f14b_battle", "இறுதியாக, சூரபத்மன் தானே போர்க்களத்துக்கு வந்தான். பல வடிவங்கள் எடுத்தான். ஒவ்வொரு வடிவத்தையும் முருகப்பெருமானின் வேல் வென்றது.",
     "At last Surapadman himself came to the battlefield. He took many forms, and the Vel of Lord Murugan overcame every one."),
    ("ss_f31_viswaroopam", "அப்போது ஒரு நொடி, முருகப்பெருமான் சூரனுக்குத் தன் விஸ்வரூபத்தைக் காட்டினார் என்கிறது கந்த புராணம். அந்தப் பேரொளியில், சூரனுக்கே உண்மை புரிந்தது. [மரபு]",
     "The Kanda Puranam says that for one moment Lord Murugan showed Sura his cosmic form, and in that great light even Sura understood the truth."),
    ("ss_f31_viswaroopam", "ஆனால் அடுத்த நொடியே, ஆணவம் மீண்டும் அவன் கண்களை மூடியது. இதுதான் ஆணவத்தின் இயல்பு. உண்மையைப் பார்த்தாலும், ஏற்க மறுக்கும்.",
     "But the very next moment, pride closed his eyes again. That is the nature of pride: it sees the truth, and still refuses it."),
    ("ss_f16_mango_tree", "கடைசியில், சூரபத்மன் கடலின் நடுவே, ஒரு பெரிய மாமரமாக மாறி நின்றான். [மரபு]",
     "Finally, Surapadman stood in the middle of the sea, transformed into a great mango tree."),
    ("ss_f16_mango_tree", "முருகப்பெருமான் தன் வேலை எறிந்தார். அந்த மாமரம், இரண்டாகப் பிளந்தது.",
     "Lord Murugan hurled his Vel, and the mango tree split in two."),

    (H, "THE SECRET"),
    ("ss_f17_peacock_rooster", "இப்போது, கதையின் தொடக்கத்தில் சொன்ன அந்த ரகசியம்.",
     "And now, the secret from the beginning of the story."),
    ("ss_f17_peacock_rooster", "பிளந்த மரத்தின் ஒரு பாதி, மயிலாக மாறியது. மறு பாதி, சேவலாக மாறியது. [மரபு]",
     "One half of the split tree became a peacock. The other half became a rooster."),
    ("ss_f15_murugan_peacock", "முருகப்பெருமான் மயிலைத் தன் வாகனமாக ஏற்றுக்கொண்டார். சேவலைத் தன் கொடியாக்கினார். அதனால்தான் அவருக்குச் சேவற்கொடியோன் என்றும் பெயர்.",
     "Lord Murugan took the peacock as his mount and made the rooster his banner. That is why he is also called Sevarkodiyon, he of the rooster banner."),
    ("ss_f15_murugan_peacock", "அதுவரை மூவுலகையும் நடுங்கவைத்த அசுரன், இப்போது இறைவனின் வாகனமாக, எப்போதும் அவர் அருகிலேயே. அடுத்த முறை கோயிலில் மயிலைப் பார்க்கும்போது, இந்தக் கதையை நினைத்துப் பாருங்கள்.",
     "The asura who once terrified the three worlds now carries the Lord, forever at his side. Next time you see the peacock in a temple, remember this story."),
    ("ss_f18_inner_light", "முருகப்பெருமான் அழித்தது, சூரனை அல்ல. அவனுடைய ஆணவத்தை என்று பெரியோர்கள் விளக்குகிறார்கள். ஆணவம் அழிந்ததும், மிஞ்சியது சேவை.",
     "Elders explain that what Lord Murugan destroyed was not Sura himself, but his arrogance. When the arrogance was gone, what remained was service."),
    ("ss_f18_inner_light", "நம் ஒவ்வொருவருக்குள்ளும் ஒரு சூரன் இருக்கிறான். கோபமாக. பொறாமையாக. ஆணவமாக. கந்த சஷ்டி கொண்டாடுவது, அந்த உள் சூரனை வெல்லத்தான்.",
     "There is a Sura inside each of us: as anger, as envy, as pride. Skanda Sashti is celebrated to conquer that inner Sura."),
    ("ss_f18_inner_light", "உங்களுக்குள் நீங்கள் வெல்ல விரும்பும் சூரன் எது? கமெண்டில் ஒரே வார்த்தையில் சொல்லுங்கள்.",
     "What is the Sura inside you that you want to conquer? Tell us in one word in the comments."),

    (H, "SOORASAMHARAM TODAY"),
    ("ss_f19_soorasamharam", "இன்று, அதே கதை, ஒவ்வொரு ஆண்டும் கந்த சஷ்டியின் ஆறாம் நாள் மாலை, திருச்செந்தூர் கடற்கரையில் மீண்டும் நிகழ்கிறது. அதுதான் சூரசம்ஹாரம்.",
     "Today the same story unfolds again every year on the evening of the sixth day of Skanda Sashti, on the shore at Thiruchendur. That is the Soorasamharam."),
    ("ss_f19_soorasamharam", "முருகப்பெருமானின் உற்சவத் திருமேனி கடற்கரைக்கு எழுந்தருள்கிறார். சூரனின் வெவ்வேறு வடிவங்கள், ஒவ்வொன்றாக வீழ்கின்றன.",
     "The festival image of Lord Murugan is carried to the shore, and Sura's different forms fall one after another."),
    ("ss_f01_shore_crowd", "லட்சக்கணக்கான பக்தர்களின் \"வெற்றிவேல் முருகனுக்கு அரோகரா!\" என்ற முழக்கம், கடலின் அலை ஓசையையும் மிஞ்சுகிறது.",
     "The roar of hundreds of thousands, \"Vetrivel Muruganukku Arohara!\", rises above the sound of the waves."),
    ("ss_f20_thirukalyanam", "மறுநாள், பல முருகன் கோயில்களில், முருகப்பெருமானுக்கும் தெய்வானைக்கும் திருக்கல்யாணம் நடக்கிறது. போருக்குப் பின், மங்கலம்.",
     "The next day, in many Murugan temples, the divine wedding of Lord Murugan and Deivanai takes place. After war, blessing."),
    ("ss_f20_thirukalyanam", "தேவர்களை மீட்ட நன்றிக்கடனாக, இந்திரன் தன் மகள் தெய்வானையை முருகப்பெருமானுக்கு மணமுடித்துக் கொடுத்தான் என்கிறது கந்த புராணம். [மரபு]",
     "The Kanda Puranam says that, in gratitude for freeing the devas, Indra gave his daughter Deivanai to Lord Murugan in marriage."),
    ("ss_f32_thiruthani", "இன்னொரு மனைவி வள்ளி, ஒரு வேடுவர் குலப் பெண். தேவலோகப் பெண்ணும், மண்ணின் மகளும். இருவரும் முருகனின் இருபுறமும். [மரபு]",
     "His other consort, Valli, was a daughter of a hunter clan. A maiden of heaven and a daughter of the earth, one on each side of Murugan."),
    ("ss_f20_thirukalyanam", "இந்த விழா திருச்செந்தூரில் மட்டுமல்ல. ஆறுபடைவீடுகள் உட்பட, உலகம் முழுவதும் உள்ள முருகன் கோயில்களில் கொண்டாடப்படுகிறது.",
     "This festival is not only at Thiruchendur. It is celebrated in Murugan temples around the world, including all six abodes."),
    ("ss_f37_batu_caves", "மலேசியாவின் பத்து மலைக் குகைக் கோயிலில், நாற்பத்திரண்டு மீட்டர் உயரமுள்ள தங்க நிற முருகன் சிலை நிற்கிறது. உலகின் மிக உயரமான முருகன் சிலைகளில் ஒன்று. [வரலாறு]",
     "At the Batu Caves temple in Malaysia stands a golden statue of Murugan about forty-two metres tall, one of the tallest Murugan statues in the world."),
    ("ss_f37_batu_caves", "அங்கே தைப்பூசத்தன்று லட்சக்கணக்கான பக்தர்கள் கூடுகிறார்கள். இலங்கையின் கதிர்காமம் முதல் உலகின் பல நாடுகள் வரை, தமிழர்கள் சென்ற இடமெல்லாம் முருகனும் சென்றிருக்கிறார்.",
     "On Thaipusam hundreds of thousands gather there. From Kataragama in Sri Lanka to many countries of the world, wherever Tamils went, Murugan went too."),

    (H, "THE FAST"),
    ("ss_f21_fasting_home", "கந்த சஷ்டி, ஐப்பசி மாதம், வளர்பிறையின் முதல் நாள் தொடங்கி, ஆறாம் நாளான சஷ்டி வரை, ஆறு நாட்கள் கொண்டாடப்படுகிறது.",
     "Skanda Sashti is celebrated for six days in the month of Aippasi, from the first day of the waxing moon to the sixth day, Sashti."),
    ("ss_f21_fasting_home", "ஐப்பசி கந்த சஷ்டி மட்டுமல்ல. ஒவ்வொரு மாதமும் வரும் வளர்பிறை சஷ்டியும், முருகனுக்கு உகந்த நாளாகக் கருதப்படுகிறது.",
     "Not only the Aippasi Skanda Sashti: the Sashti of the waxing moon every month is also held dear to Murugan."),
    ("ss_f21_fasting_home", "பல பக்தர்கள் இந்த ஆறு நாட்களும் விரதம் இருக்கிறார்கள். சிலர் ஒரு வேளை மட்டும் உண்கிறார்கள். சிலர் பால், பழம் மட்டும். உங்கள் உடல்நிலைக்கு ஏற்பவும், உங்கள் குடும்ப மரபுப்படியும் விரதம் இருங்கள்.",
     "Many devotees fast for all six days: some eat one meal a day, some only milk and fruit. Fast according to your health and your family's tradition."),
    ("ss_f22_kavasam", "இந்த நாட்களில் பல வீடுகளில் ஒலிப்பது, கந்த சஷ்டி கவசம். பாலன் தேவராய சுவாமிகள் இயற்றிய இந்தக் கவசம், முருக பக்தர்களின் அன்றாடப் பாராயணம்.",
     "In these days, the Kanda Sashti Kavasam is heard in many homes. Composed by Balan Devaraya Swamigal, it is the daily prayer of Murugan devotees."),
    ("ss_f22_kavasam", "\"சஷ்டியை நோக்கச் சரவண பவனார், சிஷ்டருக்கு உதவும் செங்கதிர் வேலோன்.\" இந்த முதல் வரியைக் கேட்டதுமே, பலருக்குத் தங்கள் வீட்டுப் பூஜை அறை நினைவுக்கு வரும்.",
     "\"Sashtiyai nokka Saravana Bhavanar…\" Hearing just this first line, many remember the prayer room of their own home."),
    ("ss_f23_mother_child", "ஒரு பழமொழியும் உண்டு. \"சஷ்டியில் இருந்தால், அகப்பையில் வரும்.\" சஷ்டி விரதம் இருந்தால் குழந்தை வரம் கிடைக்கும் என்று, பலர் இந்த விரதம் இருக்கிறார்கள். இது பக்தர்களின் நம்பிக்கை. [நம்பிக்கை]",
     "There is a saying: \"Keep the Sashti fast, and it comes to the womb.\" Many keep this fast praying for a child. This is the devotees' belief."),

    (H, "CLOSING"),
    ("ss_f24_six_abodes", "ஆறு முகங்கள். ஆறு நாட்கள். ஆறு படைவீடுகள். திருப்பரங்குன்றம், திருச்செந்தூர், பழனி, சுவாமிமலை, திருத்தணி, பழமுதிர்ச்சோலை.",
     "Six faces. Six days. Six abodes: Thiruparankundram, Thiruchendur, Palani, Swamimalai, Thiruthani, Pazhamudircholai."),
    ("ss_f28_parankundram", "ஒவ்வொரு படைவீட்டுக்கும் ஒரு கதை. திருப்பரங்குன்றத்தில், போர் வெற்றிக்குப் பின், தெய்வானையுடன் திருமணம். [மரபு]",
     "Each abode has its own story. At Thiruparankundram, after the victory, the wedding with Deivanai."),
    ("ss_f12_army_shore", "திருச்செந்தூரில், சூரனை வென்ற வெற்றி. நாம் இன்று பார்த்த கதை.",
     "At Thiruchendur, the victory over Sura: the story we saw today."),
    ("ss_f29_palani_fruit", "பழனியில், நாரதர் கொண்டுவந்த ஞானப்பழம். உலகைச் சுற்றி வந்தவருக்கே பழம் என்ற போட்டி. பழம் கிடைக்காத கோபத்தில், அனைத்தையும் துறந்து மலைமேல் நின்றார் முருகப்பெருமான். [மரபு]",
     "At Palani, the fruit of wisdom brought by Narada, a contest to circle the world for it, and Murugan who, denied the fruit, renounced everything and stood on the hill."),
    ("ss_f29_palani_fruit", "\"பழம் நீ\" என்று அன்னையும் தந்தையும் அவரைச் சமாதானப்படுத்தினார்கள். அதனால்தான் அந்த இடத்துக்குப் பழனி என்று பெயர் வந்தது என்று சொல்லப்படுகிறது. [மரபு]",
     "\"You are the fruit\", his mother and father told him, and that, it is said, is how Palani got its name."),
    ("ss_f39_kavadi", "பழனிக்கு இன்னொரு கதையும் உண்டு. அகத்தியருக்காக இரண்டு மலைகளைத் தோளில் சுமந்து சென்ற இடும்பன் என்ற அசுரனை, முருகன் பழனியில் தடுத்தார் என்கிறது மரபு. [மரபு]",
     "Palani has another story: tradition says Murugan stopped there the asura Idumban, who was carrying two hills on his shoulders for the sage Agastya."),
    ("ss_f39_kavadi", "தோளில் இரண்டு பக்கமும் சுமை கொண்ட அந்தக் காட்சியிலிருந்தே, இன்று பக்தர்கள் சுமக்கும் காவடி மரபு தொடங்கியது என்று சொல்லப்படுகிறது. [மரபு]",
     "That image of a load balanced on both shoulders, it is said, is where the kavadi that devotees carry today began."),
    ("ss_f30_swamimalai", "சுவாமிமலையில், பிரணவ மந்திரமான ஓம் என்பதன் பொருளை, தந்தை சிவபெருமானுக்கே உபதேசித்தார். அதனால் அவர், சுவாமிநாதன். தந்தைக்கே குருவானவர். [மரபு]",
     "At Swamimalai he taught the meaning of the Pranava, Om, to his own father Lord Shiva. So he is Swaminathan: the guru of his own father."),
    ("ss_f30_swamimalai", "அதற்கு முன், படைப்புக் கடவுள் பிரம்மாவிடமே ஓம் என்பதன் பொருளைக் கேட்டார் சிறுவன் முருகன். பதில் சொல்ல முடியாத பிரம்மாவைச் சிறையிலிட்டார் என்றும் கதை சொல்கிறது. [மரபு]",
     "Before that, the story goes, the boy Murugan asked Brahma himself, the creator, the meaning of Om, and imprisoned him when he could not answer."),
    ("ss_f32_thiruthani", "திருத்தணியில், போருக்குப் பின் கோபம் தணிந்து அமர்ந்தார். தணிகை என்ற பெயரே, அதைச் சொல்கிறது. வள்ளியை மணந்ததும் இங்கேதான் என்கிறது மரபு. [மரபு]",
     "At Thiruthani he sat with his anger calmed after the war; the very name Thanigai says so. Tradition says he married Valli here."),
    ("ss_f33_avvaiyar", "பழமுதிர்ச்சோலையில், நாவல் மரத்தின் மேல் சிறுவனாக அமர்ந்து, ஔவையாரிடம் கேட்டார்: \"சுட்ட பழம் வேண்டுமா? சுடாத பழம் வேண்டுமா?\" பெரும் புலவரையே சிந்திக்க வைத்த கேள்வி. [மரபு]",
     "At Pazhamudircholai, sitting as a boy in a jamun tree, he asked Avvaiyar: \"Do you want hot fruit, or cold fruit?\" A question that made even the great poet think."),
    ("ss_f24_six_abodes", "முதல் படைவீடான திருப்பரங்குன்றத்தின் முழுக் கதை, நம் சேனலில் ஏற்கனவே இருக்கிறது. மற்ற படைவீடுகளின் கதைகளும் வர இருக்கின்றன.",
     "The full story of Thiruparankundram, the first abode, is already on our channel. The stories of the other abodes are coming."),
    ("ss_f19_soorasamharam", "இந்தக் கந்த சஷ்டியில், உங்களுக்குள் இருக்கும் சூரனை வெல்ல, முருகப்பெருமான் துணை நிற்கட்டும்.",
     "This Skanda Sashti, may Lord Murugan stand with you to conquer the Sura within."),
    ("ss_f01_shore_crowd", "நீங்கள் எந்தப் படைவீட்டுக்குச் சென்றிருக்கிறீர்கள்? சூரசம்ஹாரத்தை நேரில் பார்த்திருக்கிறீர்களா? கமெண்டில் சொல்லுங்கள். வெற்றிவேல் முருகனுக்கு அரோகரா!",
     "Which abode have you visited? Have you seen the Soorasamharam in person? Tell us in the comments. Vetrivel Muruganukku Arohara!"),
    ("ss_f25_temple_sunset", "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.",
     "For more temple histories, fascinating facts and truths… subscribe to our channel! Every temple has a story."),
]

DIR = "output/skanda-sashti/"


def write():
    ta = ["# கந்த சஷ்டி — story narration (formal Tamil, Pallavi)",
          "**Ascension – The Sacred Journey** | Long video | seasonal pillar (Aippasi) | generated by tools/ss_script.py",
          "Labels: [மரபு] tradition, [நம்பிக்கை] devotees' belief, [வரலாறு] literary/historical record.", ""]
    en = ["# Skanda Sashti – English subtitles (line-for-line)", ""]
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
    open(DIR + "ss_tamil_script.md", "w", encoding="utf-8").write("\n".join(ta) + "\n")
    open(DIR + "ss_english_subtitles.md", "w", encoding="utf-8").write("\n".join(en) + "\n")
    lines = [i for i in SCRIPT if i[0] != H]
    print(n, "scenes,", len(lines), "lines,", sum(len(re.sub(r"\[[^\]]*\]", "", t).split()) for _, t, _ in lines), "words")


if __name__ == "__main__":
    write()
