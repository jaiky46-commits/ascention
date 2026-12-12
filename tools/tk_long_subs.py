r"""Thirukkadaiyur long video: .ta.srt + .en.srt.
Timings = faster-whisper (small) sentence segments of the video's own audio (scratchpad tk\asr.json, copied to D:\...\thirukkadaiyur\asr_draft.json);
TEXT = the ASR draft corrected by hand against the video's burned captions (whisper-small garbles Tamil) + an English line per cue.
Row format  i0-i1 | Tamil | English   (cue runs from the start of ASR segment i0 to the end of i1)  or  @start-end | Tamil | English  (explicit seconds).
Needs a native-Tamil proofread before upload (flagged in UPLOAD_PACK_long.txt).
"""
import json
import os
import textwrap

P = r"D:\Claude Project\Perumal\thirukkadaiyur"
ROWS = r"""
0-0|ஒரு சிறுவனுக்காக மரணத்தையே காலால் உதைத்த கடவுள்|A god who kicked death itself for the sake of a boy
1-2|இது வெறும் கதையா? ஆனால்...|Is this just a story? But...
3-4|ஆயிரம் ஆண்டுகளுக்கு முன் ஒரு வணிகர், இந்தக் கோயிலில் ஒரு கல்வெட்டை விட்டுச் சென்றார்|A thousand years ago a merchant left an inscription in this temple
5-6|அந்தக் கல்லில், இந்தக் கடவுளின் பெயர் இருக்கிறது|On that stone is the name of this god
7-8|அமாவாசை இரவில் ஒரு பக்தனுக்காக வானில் நிலவு வந்ததாகச் சொல்லும் கோயிலும் இதுதான்|This is also the temple said to have raised a moon on a new-moon night for a devotee
9-9|இன்றும் அறுபது வயதைத் தொட்டவர்கள் தேடி வரும் கோயிலும் இதுதான்|And the temple that people who turn sixty still seek out
10-10|திருக்கடையூர்|Thirukkadaiyur
11-11|இந்தக் கோயிலின் ஏழு அதிசயங்களைப் பார்ப்போம்|Let us look at the seven wonders of this temple
12-12|இது நம்பிக்கை|This is belief
13-13|எது கல்லில் உள்ள ஆதாரம் என்பதையும் தனித்தனியாகச் சொல்கிறேன்|And what is evidence in stone, I will tell separately
14-14|முதலில், இந்தக் கோயில் எங்கே இருக்கிறது?|First, where is this temple?
15-16|மயிலாடுதுறையிலிருந்து கிழக்கே, கடலுக்கு அருகில் இருக்கிறது|East of Mayiladuthurai, near the sea
17-17|திருக்கடையூர், காவிரியின் தென்கரைத் தலம்|Thirukkadaiyur, a shrine on the south bank of the Kaveri
18-18|பழைய பெயர் திருக்கடவூர்|Its old name is Thirukkadavur
19-20|தேவார மூவரான அப்பரும், சம்பந்தரும், சுந்தரரும் இந்தத் தலத்தைப் பாடியிருக்கிறார்கள்|The Devaram trio, Appar, Sambandar and Sundarar, have sung this shrine
21-22|சிவன் தீயவர்களை அடக்கிய எட்டு வீரத் தலங்கள் உண்டு, அட்ட வீரட்டானம் என்று பெயர்|There are eight heroic shrines where Shiva subdued the wicked, called Ashta Veerattanam
23-23|அவற்றில் ஒன்று இது|This is one of them
24-25|முதல் அதிசயம்: மறைந்திருக்கும் எமன். கதையை முதலில் சொல்கிறேன்|First wonder: the hidden Yama. First, the story
26-26|மிருகண்டு முனிவருக்கும் அவர் மனைவிக்கும் நீண்ட காலம் பிள்ளை இல்லை|Sage Mrikandu and his wife had no child for a long time
27-27|சிவனிடம் வேண்டினார்கள்|They prayed to Shiva
28-28|மரபுக் கதைப்படி, ஒரு கேள்வி வந்தது|According to tradition, a question came
29-30|அறிவு நிறைந்த, குறைந்த ஆயுளுள்ள மகன் வேண்டுமா, அல்லது நீண்ட ஆயுளுள்ள அறிவில்லாத மகன் வேண்டுமா?|Do you want a wise son with a short life, or a dull son with a long life?
31-31|அவர்கள் முதல் வரத்தைக் கேட்டார்கள்|They asked for the first boon
32-32|பிறந்தவன் மார்க்கண்டேயன்|The boy born was Markandeya
33-33|பதினாறு வயதில் உயிர் பிரியும் என்பது விதி|His fate: life would leave at sixteen
34-34|அந்த நாள் நெருங்கியது, பெற்றோர் கண்ணீர் விட்டார்கள்|That day drew near, and his parents wept
35-35|சிறுவன் பயப்படவில்லை. சிவலிங்கத்தைப் பூசை செய்துகொண்டே இருந்தான்|The boy was not afraid. He kept worshipping the Shivalingam
36-36|எமன் வந்தான், பாசக்கயிற்றை வீசினான்|Yama came and threw his noose
37-37|சிறுவன் லிங்கத்தைக் கட்டிப்பிடித்தான்|The boy hugged the lingam
38-38|கயிறு சிறுவனையும் லிங்கத்தையும் சேர்த்துச் சுற்றியது|The rope wrapped around the boy and the lingam together
39-39|லிங்கத்திலிருந்து சிவன் வெளிப்பட்டார்|Shiva appeared from the lingam
40-40|எமனைக் காலால் உதைத்தார்|And kicked Yama
41-41|அதனால்தான் இங்கே அவர் பெயர் காலசம்ஹார மூர்த்தி, காலனை அழித்தவர்|That is why his name here is Kalasamhara Murthy, the destroyer of Yama
42-42|இப்போது அதிசயத்துக்கு வருவோம்|Now to the wonder
43-44|இந்த மூர்த்தியின் திருவடியில் எமன் இருக்கிறார் என்று கதை|The story says Yama lies at this idol's feet
45-46|ஆனால் சாதாரணமாக தரிசனம் செய்யும்போது எமனைப் பார்க்க முடியாது என்கிறார்கள்|But in an ordinary darshan, they say, Yama cannot be seen
47-48|பூசை நேரத்தில் பீடத்தைத் திறக்கும்போதுதான் அவர் தெரிவார் என்று|He is visible only when the pedestal is opened at puja time
49-49|கோயில் தகவல்கள் சொல்கின்றன|Temple sources say
50-50|மரணம் இங்கே மறைந்திருக்கிறது, அதுவே இந்தக் கோயிலின் செய்தி|Death lies hidden here, and that is the message of this temple
51-51|இரண்டாவது அதிசயம்: லிங்கத்தின் மேல் ஒரு தழும்பு|Second wonder: a mark on the lingam
52-52|எமனின் கயிறு பட்ட இடத்தில் இன்றும் லிங்கத்தில் ஒரு தழும்பு தெரியும் என்கிறது மரபு|Tradition says a mark still shows on the lingam where Yama's rope touched
53-53|இதை நான் உறுதி செய்ய முடியவில்லை. இதற்கு எழுத்து ஆதாரம் எனக்குக் கிடைக்கவில்லை|I could not confirm this. I found no written evidence for it
54-54|அதனால் இதை நம்பிக்கை என்றே சொல்கிறேன்|So I call it belief
55-58|நீங்கள் நேரில் பார்த்திருந்தால், கமெண்டில் சொல்லுங்கள்|If you have seen it in person, tell us in the comments
59-59|மூன்றாவது அதிசயம்|The third wonder
60-60|நமது ஷார்ட்ஸில் கேட்ட அதே கேள்வி|The same question we asked in our Shorts
61-61|எமனே இல்லாத உலகத்தில் என்ன நடந்தது?|What happened in a world with no Yama?
62-62|யாரும் சாகவில்லை|Nobody died
63-63|முதலில் அது வரம்போல் தெரிந்தது|At first it looked like a boon
64-64|ஆனால் பிறப்பு நிற்கவில்லை|But births did not stop
65-65|முதியவர்கள், நோயாளிகள், காயம்பட்டவர்கள், யாருக்கும் விடுதலை இல்லை|The old, the sick, the wounded, none found release
66-66|பூமிக்குப் பாரம் தாங்கவில்லை. பூமாதேவி சிவனிடம் வந்து வேண்டினாள்|The earth could not bear the weight. Bhoomadevi came and pleaded with Shiva
67-67|மரணம் இல்லாவிட்டால் வாழ்க்கையும் நிற்காது, ஆனால் நிம்மதியும் இருக்காது|Without death life will not stop, but peace will not remain either
68-68|சிவன் எமனை விடுவித்தார், ஒரு எச்சரிக்கையுடன்|Shiva freed Yama, with a warning
69-69|ஆனால் இந்த இடத்தில் கதைகள் வேறுபடுகின்றன|But at this point the stories differ
70-70|எமன் இறந்து பின் உயிர் பெற்றார் என்று சில பதிப்புகள் சொல்கின்றன|Some versions say Yama died and then came back to life
71-71|காலடியில் அடக்கப்பட்டு, பின் விடுவிக்கப்பட்டார் என்று சில பதிப்புகள் சொல்கின்றன|Some say he was held under the foot and then released
72-72|எமன் உயிர் பெற்றது திருப்பைஞ்ஞீலியில் என்று ஒரு மரபும் உண்டு|One tradition says Yama revived at Thirupainjeeli
73-73|இந்தக் கதையே வேறு ஊரில் நடந்தது என்று சொல்பவர்களும் உண்டு|Some say this very story happened in another town
74-74|எது எப்படியோ, மார்க்கண்டேயன் என்றும் பதினாறாகவே இருந்தார் என்பதில் பக்தர்களுக்கு ஐயம் இல்லை|Either way, devotees have no doubt that Markandeya stayed sixteen forever
75-75|நான்காவது அதிசயம். இதுதான் இன்றைய வீடியோவின் இதயம். இதுவரை சொன்னது மரபு, இனி சொல்வது கல்|Fourth wonder. This is the heart of today's video. So far, tradition; now, stone
76-76|ராஜராஜ சோழனின் பதின்மூன்றாம் ஆட்சி ஆண்டு, கி.பி. தொள்ளாயிரத்துத் தொண்ணூற்றெட்டு|The thirteenth regnal year of Rajaraja Chola, 998 CE
77-77|தஞ்சைப் பெரிய கோயில் எழுவதற்கும் முன்பு|Even before the Thanjavur Big Temple rose
78-78|இந்தக் கோயிலின் தெற்குச் சுவரில் ஒரு கல்வெட்டு வெட்டப்படுகிறது|An inscription is cut on this temple's south wall
79-79|அதில் ஒரு வணிகர் பெயர் இருக்கிறது|It carries the name of a merchant
80-80|உதய சந்திரன் அமுதகன்|Udaya Chandiran Amudhagan
81-81|அவருக்கு இன்னொரு பெயரும் இருந்தது|He had another name too
82-82|காலகால மயிலட்டி|Kalakala Mayilatti
83-83|கவனியுங்கள், காலகாலன்|Notice it: Kalakalan
84-84|காலனுக்கே காலன் என்று பொருள்|It means the Death of Death
85-85|அவர் கோயில் நிலத்தை வாங்கினார், ஊர்ச்சபை அதற்கு வரி நீக்கியது|He bought temple land, and the village assembly lifted its tax
86-86|பதிலாக, ஒவ்வொரு ஆண்டும் கோயிலுக்கு நெல் தர வேண்டும்|In return, paddy was to be given to the temple every year
87-87|வழிபாட்டுக்கும், மூன்று விளக்குகளுக்கும்|For worship and for three lamps
88-88|ஆயிரம் ஆண்டுகளுக்கு முன், மூன்று விளக்குகள் எரிய ஒரு வணிகர் செய்த ஏற்பாடு இருக்கிறது|A merchant's arrangement to keep three lamps burning a thousand years ago is on record
89-89|இந்தக் கல்வெட்டுகள் இங்குள்ள கடவுளைக் காலகால தேவர் என்று அழைக்கின்றன|These inscriptions call the god here Kalakala Devar
90-90|ஆய்வாளர் பாலசுப்பிரமணியம், இந்த வணிகர் கோயிலை அமைக்க உதவியிருக்கலாம் என்று கருதுகிறார்|Scholar Balasubrahmanyam thinks this merchant may have helped build the temple
91-91|அடுத்த கல்வெட்டு, ராஜேந்திர சோழன் காலம்: சித்திரைத் திருவிழா எட்டு நாட்களுக்கு நெல்|Next inscription, Rajendra Chola's time: paddy for the eight-day Chithirai festival
92-92|ஆயிரத்து ஐம்பத்து நான்காம் ஆண்டு|The year 1054
93-93|பதினேழு பேருக்கு உணவளிக்க நிலக்கொடை|A land gift to feed seventeen people
94-94|இன்னொரு கல்வெட்டு|Another inscription
95-95|முதலாம் குலோத்துங்கன் காலம், சுமார் ஆயிரத்துத் தொண்ணூற்றேழில்|In Kulothunga I's time, around 1097
96-96|பத்து சிவயோகிகளுக்குத் தினமும் உணவு. எங்கே தெரியுமா?|Daily food for ten Shiva yogis. Do you know where?
97-97|மார்க்கண்டேயன் மடத்தில்|In the Markandeya monastery
98-98|பார்த்தீர்களா? சிறுவனின் பெயரே ஒரு மடத்தின் பெயராகக் கல்லில் இருக்கிறது|See? The boy's own name is cut in stone as the name of a monastery
99-99|அதற்கும் முன்பே, ஏழாம் நூற்றாண்டில், அப்பர் இந்த நிகழ்வைத் தேவாரத்தில் பாடியிருக்கிறார்|Even earlier, in the seventh century, Appar sang this event in the Devaram
100-100|இப்போது நேர்மையாக ஒன்று சொல்கிறேன்|Now let me say one thing honestly
101-101|இந்தக் கல்வெட்டுகள் எமன் உதைபட்டான் என்பதற்கு ஆதாரம் அல்ல|These inscriptions are not evidence that Yama was kicked
102-102|ஆனால் இந்த நம்பிக்கை ஆயிரம் ஆண்டுகளுக்கு மேல் பழையது என்பதற்கு ஆதாரம்|But they are evidence that this belief is over a thousand years old
103-103|அந்தப் பெயரைத் தன் பெயராகவே வைத்துக்கொண்ட மனிதர் வாழ்ந்தார் என்பதற்கும் ஆதாரம்|And that a man lived who took that very name as his own
104-104|இந்த ஒரு கோயிலின் சுவர்களில் சோழப் பேரரசின் வரலாறே ஓடுகிறது|On the walls of this one temple runs the history of the Chola empire
105-105|ராஜராஜன் ஆட்சி தொடங்கியபோது சோழ நாடு இவ்வளவுதான்|When Rajaraja's reign began, the Chola land was only this big
106-106|அவர் ஆட்சியின் முடிவில் வேங்கி முதல் இலங்கையின் வடபகுதி வரை|By the end of his reign, from Vengi to northern Lanka
107-107|அவர் மகன் ராஜேந்திரன் படையைக் கங்கை வரை அனுப்பினான்|His son Rajendra sent his army as far as the Ganga
108-108|கப்பல்கள் கடல் கடந்து கடாரம் வரை சென்றன|Ships crossed the sea as far as Kadaram
109-109|அந்தப் பெரும் காலத்திலும், இந்தக் கோயிலின் திருவிழாவுக்கான நெல் கணக்கு கல்லில் எழுதப்பட்டது|Even in that grand age, this temple's festival paddy accounts were written in stone
110-110|பிறகு பேரரசு சுருங்கியது|Then the empire shrank
111-111|கி.பி. ஆயிரத்து இருநூற்று எழுபத்தொன்பதில் சோழ அரசு முடிந்தது|The Chola rule ended in 1279 CE
112-112|ஆனால் இந்தக் கோயிலில் இன்றும் விளக்குகள் எரிகின்றன|But the lamps in this temple still burn today
113-113|மரணத்தை வென்ற கோயில், ஒரு பேரரசின் மரணத்தையும் கடந்து நிற்கிறது|The temple that beat death stands beyond the death of an empire
114-114|ஐந்தாவது அதிசயம்: இந்தக் கோயிலின் பெயரிலேயே ஒரு ரகசியம்|Fifth wonder: a secret in this temple's very name
115-115|மூலவர் பெயர் அமிர்தகடேஸ்வரர்|The main deity's name is Amirthaghateswarar
116-116|அமிர்தம் என்றால் அமுதம், கடம் என்றால் குடம். அமுதக் குடத்தின் இறைவன்|Amirtham is nectar, kadam is pot: the Lord of the nectar pot
117-117|மரபுப்படி, பாற்கடலைக் கடைந்து கிடைத்த அமுதக் குடத்தை விநாயகர் இங்கே கொண்டு வந்தார்|By tradition, Vinayagar brought here the nectar pot won from churning the milk ocean
118-118|அந்த அமுதமே லிங்கமாக ஆனது என்று ஒரு பதிப்பு சொல்கிறது|One version says the nectar itself became the lingam
119-119|விநாயகர் லிங்கம் அமைத்து அமுதத்தை ஊற்றினார் என்று இன்னொரு பதிப்பு சொல்கிறது|Another says Vinayagar set up a lingam and poured the nectar on it
120-120|அதனால்தான் ஆயுளுக்கான தலமாக இது மாறியது என்று மரபு|That is why it became the shrine for long life, says tradition
121-121|பாருங்கள், அமுதமும் இங்கே, மரணத்தை உதைத்ததும் இங்கே|See, the nectar is here, and the kicking of death is here
122-122|இரண்டு கதைகளும் ஒரே செய்தியைச் சொல்கின்றன: நீண்ட ஆயுள்|Both stories give one message: a long life
123-123|ஆறாவது அதிசயம்: இந்தக் கோயிலின் மிகப் பெரிய கதை|Sixth wonder: the biggest story of this temple
124-124|இந்த முறை கதை கடவுளைப் பற்றியது அல்ல, ஒரு மனிதனைப் பற்றியது|This time the story is not about a god but about a man
125-125|இந்தக் கோயிலில் ஒரு பூசாரி இருந்தார், சுப்பிரமணியன்|This temple had a priest, Subramanian
126-126|அவர் எப்போதும் அபிராமி அன்னையின் தியானத்திலேயே இருந்தார்|He was always lost in meditation on Mother Abirami
127-127|பூ கொடுத்தாலும் அன்னை, பேசினாலும் அன்னை|Giving flowers, Mother; speaking, Mother
128-128|மக்கள் அவரைப் பைத்தியம் என்றார்கள்|People called him mad
129-129|ஒரு நாள், தஞ்சையை ஆண்ட மன்னர் சரபோஜி கோயிலுக்கு வந்தார்|One day King Serfoji, ruler of Thanjavur, came to the temple
130-131|இவர் முதலாம் சரபோஜி என்று சிலரும், இரண்டாம் சரபோஜி என்று சிலரும் சொல்கிறார்கள்|Some say Serfoji the First, others Serfoji the Second
132-133|இது முதலாம் சரபோஜியைக் காட்டும், ஆயிரத்துத் தொள்ளாயிரத்து ஐம்பத்தெட்டாம் ஆண்டின் ஒரு பழைய அச்சுப் படம்|An old printed picture from 1958, said to show Serfoji the First
134-134|மன்னர் பார்த்தார். பூசாரி தன்னையே மறந்து நின்றார்|The king looked. The priest stood, lost to himself
135-135|இன்று என்ன திதி என்று மன்னர் கேட்டார்|The king asked what lunar day it was
136-136|அன்றைக்கு அமாவாசை|That day was the new moon
137-137|ஆனால் அவர் மனதில் அபிராமியின் முகம்|But in his mind was Abirami's face
138-138|முழு நிலவு போலத் தெரிந்தது|It looked like a full moon
139-139|பௌர்ணமி என்று சொல்லிவிட்டார்|He said: full moon!
140-140|சபை சிரித்தது|The court laughed
141-141|மன்னருக்குக் கோபம்: இன்றிரவு வானில் நிலவு வராவிட்டால் உனக்கு மரண தண்டனை|The king was angry: if no moon appears tonight, the penalty is death
142-142|தண்டனை என்ன என்பதிலும் கதைகள் வேறுபடுகின்றன|Even about the punishment the stories differ
143-143|தீ என்று சிலர், வாள் என்று சிலர்|Fire, say some; a sword, say others
144-144|இரவு வந்தது|Night came
145-145|வானம் இருட்டு, நிலவுக்கு வழியே இல்லை|The sky was dark, with no sign of a moon
146-146|ஒரு பிரபலமான பதிப்பு சொல்கிறது|A popular version says
147-147|தீக்குழிக்கு மேல் கயிறுகளால் கட்டிய ஓர் உறி|A rope sling hung over a fire pit
148-148|ஒரு பாடல் முடியும்போது ஒரு கயிறு அறுக்கப்படும்|When a song ends, one rope is cut
149-149|அவர் பாடத் தொடங்கினார்|He began to sing
150-150|ஒரு பாடலின் கடைசிச் சொல், அடுத்த பாடலின் முதல் சொல்: அந்தாதி|The last word of one song is the first of the next: Anthadhi
151-151|ஒன்று, பத்து, ஐம்பது, எழுபது|One, ten, fifty, seventy
152-152|கயிறுகள் குறைந்தன, நெருப்பு மேலே வந்தது|The ropes grew fewer and the fire rose
153-153|எழுபத்தொன்பதாவது பாடல்|The seventy-ninth song
154-154|விழிக்கே அருளுண்டு அபிராம வல்லிக்கு|Grace flows from the eyes of Abirami Valli
155-155|அபிராமி தோன்றினாள்|Abirami appeared
156-156|தன் காதணியைக் கழற்றி வானில் எறிந்தாள்|She took off her earring and flung it into the sky
157-157|அமாவாசை வானில் அது முழு நிலவு போல ஒளிர்ந்தது|In the new-moon sky it shone like a full moon
158-158|காதணி அல்ல, கால்சிலம்பு என்று சொல்லும் பதிப்பும் உண்டு|Some versions say it was not an earring but an anklet
159-159|மன்னர் கீழே விழுந்து வணங்கினார்|The king fell down and bowed
160-160|அபிராமி பட்டர் என்ற பெயர் அப்போது வந்தது என்கிறது மரபு|Tradition says the name Abirami Bhattar came then
161-161|அவர் மீதிப் பாடல்களையும் பாடி முடித்தார்|He finished singing the remaining songs
162-162|நூறு பாடல்கள், அதுதான் அபிராமி அந்தாதி|One hundred songs: that is Abirami Anthadhi
163-163|இந்த நிலவு வரலாற்றுப் பதிவா? இல்லை. இது மரபுக் கதை|Is this moon a historical record? No. It is a traditional story
164-164|ஆனால் அந்த நூறு பாடல்கள் உண்மை|But those hundred songs are real
165-165|இன்றும் ஒவ்வோர் அமாவாசையிலும் இந்தக் கோயிலில் அபிராமி பட்டர் விழா நடக்கிறது|Even today, on every new-moon day, an Abirami Bhattar festival is held in this temple
166-166|ஏழாவது அதிசயம்: இது கதையல்ல, இன்றும் உங்கள் கண் முன் நடப்பது|Seventh wonder: not a story, but happening before your eyes today
167-167|இந்தக் கோயிலில் கூட்டம் கூடுவது பிறந்த நாளுக்கு|The crowds in this temple gather for birthdays
168-168|அறுபது வயது: சஷ்டியப்தபூர்த்தி, அறுபதாம் கல்யாணம்|Age sixty: Sashtiabdapoorthi, the sixtieth wedding
169-169|எண்பது வயது: சதாபிஷேகம்|Age eighty: Sathabhishekam
@555.2-569.5|ஏன் இங்கே? மரணம் தொட்ட இடத்தில் நீண்ட ஆயுளுக்கு நன்றி சொல்ல வேண்டும் என்பது நம்பிக்கை|Why here? The belief is that thanks for a long life should be given where death was touched
@570.0-575.7|பதினாறு வயதில் உயிருக்காகக் கெஞ்சிய ஒரு சிறுவன். அறுபது வயதில் நன்றி சொல்ல வரும் ஒரு தம்பதி|A boy who begged for his life at sixteen. A couple who come to give thanks at sixty
@576.0-579.5|அந்த இரண்டுக்கும் நடுவில்தான் நம் வாழ்க்கை|Our life lies between those two
@580.2-582.2|இதுதான் திருக்கடையூர்|This is Thirukkadaiyur
177-177|ஆயிரம் ஆண்டுக் கல்வெட்டும்|A thousand-year-old inscription
178-178|நூறு பாடல்களும், ஒரு சிறுவனின் கதையும்|A hundred songs and a boy's story
179-179|ஒரே இடத்தில்|In one place
180-180|உங்களுக்கு எந்த அதிசயம் மிகவும் பிடித்தது?|Which wonder do you like most?
181-181|கமெண்டில் சொல்லுங்கள்|Tell us in the comments
182-183|உங்கள் ஊரில் இப்படி ஒரு கல்வெட்டு உள்ள கோயில் இருந்தால், அதையும் எழுதுங்கள்|If your town has a temple with such an inscription, write that too
184-184|அடுத்த வீடியோ அதுவாக இருக்கலாம்|It could be the next video
185-185|இந்த வீடியோ பிடித்திருந்தால்|If you liked this video
186-186|சப்ஸ்க்ரைப் செய்யுங்கள்|Subscribe
187-187|ஓம் நமசிவாய|Om Namah Shivaya
"""


def ts(t):
    h, r = divmod(max(t, 0), 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def wrap(t, n):
    L = textwrap.wrap(t, n, break_long_words=False)
    return "\n".join(["\n".join(L[i:i + 2]) for i in range(0, len(L), 2)][0:1]) if len(L) <= 2 else \
        "\n".join(" ".join(L[i:i + 2]) for i in range(0, len(L), 2))


def main():
    asr = json.load(open(os.path.join(P, "asr_draft.json"), encoding="utf-8"))
    cues = []
    for ln in ROWS.strip().splitlines():
        head, ta, en = ln.split("|")
        if head.startswith("@"):
            a, b = map(float, head[1:].split("-"))
        else:
            i0, i1 = map(int, head.split("-"))
            a, b = asr[i0]["s"], asr[i1]["e"]
        cues.append([a, b, ta, en])
    cues.sort(key=lambda c: c[0])
    for k in range(len(cues) - 1):                       # no overlaps; a cue may not outlast the next one's start
        cues[k][1] = min(cues[k][1] + 0.15, cues[k + 1][0] - 0.03)
        if cues[k][1] - cues[k][0] < 0.8:
            cues[k][1] = cues[k][0] + 0.8 if cues[k][0] + 0.8 < cues[k + 1][0] else cues[k + 1][0] - 0.03
    for lang, idx, width in (("ta", 2, 34), ("en", 3, 40)):
        out = []
        for n, c in enumerate(cues, 1):
            L = textwrap.wrap(c[idx], width, break_long_words=False)
            body = "\n".join(" ".join(L[i:i + 1]) for i in range(len(L))) if len(L) <= 2 else "\n".join([" ".join(L[: (len(L) + 1) // 2]), " ".join(L[(len(L) + 1) // 2:])])
            out.append(f"{n}\n{ts(c[0])} --> {ts(c[1])}\n{body}\n")
        open(os.path.join(P, f"thirukkadaiyur_long.{lang}.srt"), "w", encoding="utf-8").write("\n".join(out))
    print(len(cues), "cues; last end", ts(cues[-1][1]))


if __name__ == "__main__":
    main()
