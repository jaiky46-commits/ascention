"""பகவத் கீதை தொடர் — Episode 1, அர்ஜுன விஷாத யோகம். The user's script (2026-10-06), line by line, with the picture
(their Flow prompts G1-G18) and an English subtitle for each line. Changes from the user's text: respectful forms for
Krishna and the elders (கிருஷ்ணர் / பேசுகிறார், பீஷ்மர், துரோணர், வியாசர்), as the user asked for kings
(2026-10-06), and the channel outro at the end in place of "subscribe and press the bell".
Verse lines are quoted in Tamil script as the user wrote them; the Sanskrit is shown on screen from the user's Gita doc.

    .venv\\Scripts\\python tools\\gita1_script.py   -> output/gita-01/gita01_tamil_script.md + gita01_english_subtitles.md
"""
import os
import re

H = "##"
SCRIPT = [
    (H, "INTRO"),
    ("g01_kurukshetra", "பகவத் கீதை. எழுநூறு ஸ்லோகங்கள். உலகின் மிகப் புகழ்பெற்ற ஆன்மீக உரையாடல்.",
     "The Bhagavad Gita. Seven hundred verses. The most famous spiritual dialogue in the world."),
    ("g01_kurukshetra", "ஆனால் ஒரு விஷயம் உங்களுக்குத் தெரியுமா? அதன் முதல் அத்தியாயத்தில், நாற்பத்தேழு ஸ்லோகங்களில், கிருஷ்ணர் பேசுவது… ஒரே ஒரு வரி.",
     "But did you know? In its first chapter, across forty-seven verses, Krishna speaks… just one line."),
    ("g01_kurukshetra", "மீதி முழுவதும் என்ன? ஒரு மாவீரனின் மனமுடைவு.",
     "And the rest? The breakdown of a great warrior."),
    ("g02_bhishma_arrows", "இன்னொரு விஷயம். இந்தக் கதை முதன்முதலில் சொல்லப்படும் நேரத்தில், போர் ஏற்கனவே தொடங்கிவிட்டது. மாபெரும் வீரர் பீஷ்மர், போர்க்களத்தில் வீழ்ந்துவிட்டார்.",
     "One more thing. By the time this story is first told, the war has already begun. The great warrior Bhishma has fallen on the battlefield."),
    ("g02_bhishma_arrows", "அந்தச் செய்தியைச் சொல்ல வந்த சஞ்சயனிடம், பார்வையற்ற மன்னர் திருதராஷ்டிரர் கேட்கிறார்: \"தொடக்கத்திலிருந்து என்ன நடந்தது? சொல்.\" அந்தக் கேள்விக்கான பதில்தான், பகவத் கீதை.",
     "To Sanjaya, who brings the news, the blind king Dhritarashtra says: \"Tell me what happened from the beginning.\" The answer to that question is the Bhagavad Gita."),
    ("g01_kurukshetra", "இன்று அந்த முதல் அத்தியாயத்தின் முழுக் கதையைப் பார்க்கப் போகிறோம். கிருஷ்ணர் பேசிய அந்த ஒரே வரி என்ன? அதைக் கேட்டபின் அர்ஜுனனுக்கு என்ன ஆனது? கடைசி வரை கூடவே இருங்கள்.",
     "Today we'll see the whole story of that first chapter. What was the one line Krishna spoke? What happened to Arjuna after he heard it? Stay with me till the end."),

    (H, "WHY THE WAR?"),
    ("g04_dice_game", "கதை புரிய, கொஞ்சம் பின்னோக்கிப் போக வேண்டும். பாண்டவர்களும் கௌரவர்களும், சகோதரர்களின் பிள்ளைகள். ஒரே குடும்பம்.",
     "To understand the story we must go back a little. The Pandavas and the Kauravas were the sons of brothers. One family."),
    ("g04_dice_game", "ஒரு சூதாட்டம். சகுனியின் சூழ்ச்சியால், பாண்டவர்கள் தங்கள் அரசையும், செல்வத்தையும், தங்களையுமே இழந்தார்கள். அதே சபையில் திரௌபதி அவமானப்படுத்தப்பட்டாள்.",
     "A game of dice. Through Shakuni's trickery the Pandavas lost their kingdom, their wealth and even themselves. In that same hall Draupadi was humiliated."),
    ("g05_forest_exile", "பன்னிரண்டு ஆண்டுகள் வனவாசம். ஒரு ஆண்டு யாருக்கும் தெரியாமல் மறைந்து வாழ்தல். அனைத்தையும் பொறுமையாக முடித்துவிட்டுத் திரும்பி வந்தார்கள் பாண்டவர்கள்.",
     "Twelve years of exile in the forest, and one year living in hiding. The Pandavas patiently completed it all and returned."),
    ("g06_peace_envoy", "அமைதிக்காகக் கிருஷ்ணரே தூது சென்றார். ஐந்து ஊர்களைக் கொடுத்தாலும் போதும் என்று பாண்டவர்கள் கேட்டதாக மகாபாரதம் சொல்கிறது.",
     "Krishna himself went as the envoy of peace. The Mahabharata says the Pandavas asked for just five villages."),
    ("g06_peace_envoy", "துரியோதனன் மறுத்தான். ஒரு ஊசி முனை அளவு நிலம் கூடத் தர மாட்டேன் என்றான். போர் தவிர்க்க முடியாததானது.",
     "Duryodhana refused. He would not give even the land on a needle's point. War became unavoidable."),
    ("g07_armies_aerial", "போருக்கு முன், கிருஷ்ணர் இரு பக்கத்துக்கும் ஒரு வாய்ப்பு கொடுத்தார். ஒரு பக்கம் அவருடைய பெரும் படை. மறு பக்கம் அவர் மட்டும். அதுவும் ஆயுதம் ஏந்தாமல்.",
     "Before the war, Krishna gave both sides a choice: on one side his great army; on the other, himself alone, and unarmed."),
    ("g07_armies_aerial", "துரியோதனன் படையைத் தேர்ந்தெடுத்தான். அர்ஜுனன் கிருஷ்ணரைத் தேர்ந்தெடுத்தான். கிருஷ்ணர், அர்ஜுனனின் தேரோட்டி ஆனார். இந்த ஒரு தேர்வுதான், பின்னால் வரும் அனைத்தையும் மாற்றியது.",
     "Duryodhana chose the army. Arjuna chose Krishna, and Krishna became Arjuna's charioteer. That one choice changed everything that followed."),

    (H, "THE BLIND KING'S QUESTION"),
    ("g03_blind_king", "அஸ்தினாபுர அரண்மனை. பார்வையற்ற மன்னர் திருதராஷ்டிரர். அவர் அருகில் சஞ்சயன். வியாச முனிவர் சஞ்சயனுக்கு ஒரு தெய்வீகப் பார்வையை வழங்கியிருந்தார்.",
     "The palace of Hastinapura. The blind king Dhritarashtra, and beside him Sanjaya, to whom the sage Vyasa had granted divine sight."),
    ("g03_blind_king", "அரண்மனையில் அமர்ந்தபடியே, போர்க்களத்தில் நடப்பதை அவனால் காண முடிந்தது. கீதையின் முதல் வரி, திருதராஷ்டிரருடையது.",
     "Sitting in the palace, he could see what was happening on the battlefield. The Gita's first line belongs to Dhritarashtra."),
    ("g03_blind_king", "\"தர்மக்ஷேத்திரே குருக்ஷேத்திரே சமவேதா யுயுத்ஸவ: மாமகா: பாண்டவாஷ்சைவ கிமகுர்வத சஞ்சய.\"",
     "\"Dharmakshetre Kurukshetre samaveta yuyutsavah, mamakah Pandavashchaiva kimakurvata Sanjaya.\""),
    ("g03_blind_king", "\"சஞ்சயா, தர்மபூமியான குருக்ஷேத்திரத்தில் போர் செய்யக் கூடிய என் மக்களும் பாண்டவர்களும் என்ன செய்தார்கள்?\"",
     "\"Sanjaya, on the field of dharma, Kurukshetra, gathered to fight, what did my sons and the Pandavas do?\""),
    ("g03_blind_king", "இந்த வரியில் ஒரு சின்ன வார்த்தையைக் கவனியுங்கள். மாமகா:. என்னுடையவர்கள். \"என் மக்கள்\" ஒரு பக்கம். \"பாண்டவர்கள்\" மறு பக்கம்.",
     "Notice one small word in this line: mamakah, mine. \"My sons\" on one side. \"The Pandavas\" on the other."),
    ("g03_blind_king", "பாண்டவர்களும் அவருடைய தம்பியின் பிள்ளைகள்தான். ஆனால் அவர் மனதில், அவர்கள் \"என்னுடையவர்கள்\" அல்ல.",
     "The Pandavas were his own brother's sons. But in his heart, they were not \"mine\"."),
    ("g03_blind_king", "என்னுடையது, உன்னுடையது என்ற இந்தப் பிரிவுதான் இந்தப் போரின் வேர் என்று பல உரையாசிரியர்கள் சுட்டிக்காட்டுகிறார்கள். கீதையின் முதல் வரியிலேயே, அந்த விதை இருக்கிறது.",
     "Many commentators point out that this division of mine and yours is the root of the war. The seed is there in the Gita's very first line."),
    ("g03_blind_king", "இன்னொன்று. தர்மக்ஷேத்திரம். போர்க்களத்தை அவரே தர்மத்தின் பூமி என்று அழைக்கிறார். அந்த பூமியில் தர்மம் எந்தப் பக்கம் நிற்கும் என்ற பயம், அந்தக் கேள்வியிலேயே ஒளிந்திருக்கிறது.",
     "And another: dharmakshetra. He himself calls the battlefield the land of dharma. The fear of which side dharma will stand on is hidden in the question itself."),

    (H, "DURYODHANA'S FEAR"),
    ("g09_duryodhana_drona", "சஞ்சயன் சொல்லத் தொடங்குகிறான். அணிவகுத்து நிற்கும் பாண்டவர் படையைக் கண்ட துரியோதனன், நேராகத் தன் ஆசிரியர் துரோணரிடம் செல்கிறான்.",
     "Sanjaya begins. Seeing the Pandava army in formation, Duryodhana goes straight to his teacher, Drona."),
    ("g09_duryodhana_drona", "அவன் முதலில் சொல்வதைக் கேளுங்கள். \"ஆசிரியரே, உங்கள் அறிவுள்ள சீடனான துருபதன் மகன் அணிவகுத்திருக்கும் இந்தப் பெரும் படையைப் பாருங்கள்.\"",
     "Listen to what he says first: \"Teacher, behold this mighty army arrayed by the son of Drupada, your own wise disciple.\""),
    ("g09_duryodhana_drona", "இது ஒரு சாதாரண வாக்கியம் அல்ல. துருபதன் மகன் திருஷ்டத்யும்னன், துரோணரைக் கொல்வதற்காகவே பிறந்தவன் என்று மகாபாரதம் சொல்கிறது. அவனுக்கும் போர்க்கலை கற்றுக்கொடுத்தவர் துரோணர்தான்.",
     "This is no ordinary sentence. The Mahabharata says Drupada's son Dhrishtadyumna was born to kill Drona, and it was Drona himself who taught him the art of war."),
    ("g09_duryodhana_drona", "\"உங்கள் சீடனே உங்களுக்கு எதிராக நிற்கிறான்.\" ஆசிரியருக்கு, ஒரு மறைமுகக் குத்தல்.",
     "\"Your own disciple stands against you.\" A veiled jab at his teacher."),
    ("g07_armies_aerial", "பிறகு பாண்டவர் பக்க வீரர்களின் பெயர்களை வரிசையாகச் சொல்கிறான். பீமனுக்கும் அர்ஜுனனுக்கும் நிகரான வீரர்கள். சாத்யகி, விராடன், துருபதன், அபிமன்யு, திரௌபதியின் மகன்கள்.",
     "Then he lists the Pandava warriors one by one, equals of Bhima and Arjuna: Satyaki, Virata, Drupada, Abhimanyu, Draupadi's sons."),
    ("g07_armies_aerial", "பிறகுதான் தன் பக்க வீரர்களைச் சொல்கிறான். பீஷ்மர், துரோணர், கர்ணன், கிருபர், அஸ்வத்தாமா. \"எனக்காக உயிரைத் துறக்கத் துணிந்த இன்னும் பல வீரர்கள்\" என்கிறான்.",
     "Only then does he name his own: Bhishma, Drona, Karna, Kripa, Ashwatthama. \"And many more heroes ready to give their lives for me,\" he says."),
    ("g09_duryodhana_drona", "இங்கே ஒரு கேள்வி. பதினொரு அக்ஷௌஹிணி படை உள்ளவன் துரியோதனன். பாண்டவர்களிடம் இருப்பது ஏழுதான். பெரிய படை அவனிடமே இருக்கிறது.",
     "Here's a question. Duryodhana had eleven akshauhinis; the Pandavas only seven. The bigger army was his."),
    ("g09_duryodhana_drona", "அப்படியிருந்தும், அவன் முதலில் பேசுவது எதிரியின் பலத்தைப் பற்றித்தான். அவன் வார்த்தைகளில் ஒளிந்திருப்பது… பயம்.",
     "And yet, the first thing he speaks of is the enemy's strength. Hidden in his words… is fear."),
    ("g09_duryodhana_drona", "கடைசியில் அவன் ஒரு கட்டளை இடுகிறான். \"நீங்கள் அனைவரும் பீஷ்மரையே காக்க வேண்டும்.\" தன் படைத்தலைவரைக் காப்பதுதான் அவன் கவலை.",
     "Finally he gives an order: \"All of you must guard Bhishma.\" Protecting his commander is his worry."),

    (H, "THE CONCHES"),
    ("g10_bhishma_conch", "துரியோதனனின் மனக்கலக்கத்தைப் புரிந்துகொண்டார் குருகுலத்தின் மூத்தவர், பாட்டனார் பீஷ்மர். அவனுக்கு உற்சாகம் கொடுக்க, சிங்கம் போல் உரத்து முழங்கித் தன் சங்கை ஊதினார்.",
     "Bhishma, the grandsire and eldest of the Kuru clan, understood Duryodhana's unease. To cheer him, he roared like a lion and blew his conch."),
    ("g10_bhishma_conch", "உடனே கௌரவர் பக்கத்தில் சங்குகள், பேரிகைகள், முரசுகள் அனைத்தும் ஒரே நேரத்தில் முழங்கின. பெரும் இரைச்சல்.",
     "At once, on the Kaurava side, conches, kettledrums and drums all sounded together. A great tumult."),
    ("g11_white_horses", "பிறகு மறு பக்கம். வெண்குதிரைகள் பூட்டிய பெரிய தேர். அதில் கிருஷ்ணரும் அர்ஜுனனும்.",
     "Then the other side: a great chariot yoked to white horses, with Krishna and Arjuna in it."),
    ("g11_white_horses", "கிருஷ்ணர் ஊதியது பாஞ்சஜன்யம். அர்ஜுனன் ஊதியது தேவதத்தம். பீமன் ஊதியது பௌண்டிரம் என்ற பெரிய சங்கு.",
     "Krishna blew the Panchajanya. Arjuna blew the Devadatta. Bhima blew the great conch Paundra."),
    ("g11_white_horses", "யுதிஷ்டிரன் அனந்தவிஜயத்தை ஊதினான். நகுலனும் சகதேவனும் சுகோஷத்தையும் மணிபுஷ்பகத்தையும் ஊதினார்கள். ஒவ்வொரு சங்குக்கும் ஒரு பெயர். ஒவ்வொரு வீரனுக்கும் ஒரு அடையாளம்.",
     "Yudhishthira blew the Anantavijaya; Nakula and Sahadeva the Sughosha and the Manipushpaka. Every conch has a name; every warrior, an identity."),
    ("g11_white_horses", "இப்போது சஞ்சயன் சொல்லும் ஒரு வரியைக் கவனியுங்கள். கௌரவர்களின் ஒலியைப் பற்றி அவன் சொன்னது, \"பெரும் இரைச்சல்\". அவ்வளவுதான்.",
     "Now notice one line of Sanjaya's. Of the Kauravas' sound he said only: \"a great tumult\". That's all."),
    ("g11_white_horses", "ஆனால் பாண்டவர்களின் சங்கொலியைப் பற்றி அவன் சொல்கிறான்: \"அந்தப் பேரொலி வானத்தையும் பூமியையும் அதிரச் செய்து, திருதராஷ்டிரன் மக்களின் இதயங்களைப் பிளந்தது.\"",
     "But of the Pandavas' conches he says: \"That uproar made heaven and earth resound, and tore the hearts of Dhritarashtra's sons.\""),
    ("g11_white_horses", "ஒருவேளை, இதைச் சொல்லும்போது சஞ்சயன் தன் மன்னரிடம், மறைமுகமாக ஒரு உண்மையைச் சொல்ல முயன்றிருக்கலாம்.",
     "Perhaps, in saying this, Sanjaya was quietly trying to tell his king a truth."),
    ("g12_arjuna_bow", "ஆயுதங்கள் மோதத் தொடங்கும் அந்த நொடி. அனுமன் கொடி பறக்கும் தேரில், அர்ஜுனன் தன் காண்டீவ வில்லை உயர்த்துகிறான்.",
     "The moment before weapons clash. In the chariot flying Hanuman's banner, Arjuna raises his bow, the Gandiva."),
    ("g12_arjuna_bow", "அம்பு எய்யப் போகிறான் என்று எல்லோரும் நினைக்கிறார்கள். ஆனால் அவன் கிருஷ்ணரிடம் திரும்பிச் சொன்னது, வேறு ஒன்று…",
     "Everyone thinks he is about to shoot. But what he turned and said to Krishna was something else…"),

    (H, "KRISHNA'S ONE LINE"),
    ("g13_chariot_between", "\"அச்யுதா, இரு படைகளுக்கும் நடுவே என் தேரை நிறுத்து. நான் யாருடன் போர் செய்ய வேண்டும் என்று பார்க்க வேண்டும்.\"",
     "\"Achyuta, halt my chariot between the two armies. I must see whom I am to fight.\""),
    ("g13_chariot_between", "ஒரு கணம் யோசித்துப் பாருங்கள். உலகைப் படைத்துக் காக்கும் இறைவன் என்று போற்றப்படுபவர் கிருஷ்ணர். அவரிடம் ஒரு மனிதன், ஒரு தேரோட்டியிடம் சொல்வது போல் சொல்கிறான்.",
     "Think about it for a moment. Krishna is worshipped as the Lord who creates and protects the world, and a man speaks to him as one would to a charioteer."),
    ("g13_chariot_between", "கிருஷ்ணர் ஒரு வார்த்தையும் பேசவில்லை. சொன்னபடியே செய்தார். ஆனால் தேரை எங்கே நிறுத்தினார் என்பதைக் கவனியுங்கள்.",
     "Krishna said not a word. He did as he was asked. But notice where he stopped the chariot."),
    ("g14_elders_ahead", "சஞ்சயன் சொல்கிறான். பீஷ்மருக்கும் துரோணருக்கும் நேர் எதிரே. அர்ஜுனனைச் சிறுவயதில் மடியில் வளர்த்த பாட்டனார் பீஷ்மர். அவனுக்கு வில்வித்தை கற்றுக்கொடுத்த குரு துரோணர்.",
     "Sanjaya says: right in front of Bhishma and Drona. Bhishma, the grandsire who raised Arjuna on his lap as a child. Drona, the guru who taught him archery."),
    ("g14_elders_ahead", "அப்போதுதான் கிருஷ்ணர் பேசுகிறார். முதல் அத்தியாயத்தில் அவர் பேசும் ஒரே வரி இதுதான்.",
     "Only then does Krishna speak. This is the only line he speaks in the first chapter."),
    ("g14_elders_ahead", "\"பார்த்த பஷ்யைதான் சமவேதான் குரூனிதி.\" \"பார்த்தா, இங்கே கூடியிருக்கும் குருக்களைப் பார்.\"",
     "\"Partha pashyaitan samavetan kurun iti.\" \"Partha, behold these Kurus gathered here.\""),
    ("g18_krishna_smile", "அவ்வளவுதான். ஆனால் இந்த ஒரு வரியில், இரண்டு வார்த்தைகள் இருக்கின்றன.",
     "That's all. But this one line holds two words."),
    ("g18_krishna_smile", "\"பார்த்தா.\" பிருதையின் மகனே. பிருதை என்பது, அர்ஜுனனின் தாய் குந்தியின் இன்னொரு பெயர். போர்க்களத்தின் நடுவில், ஒரு வீரனை அவன் தாயின் பெயரால் அழைக்கிறார் கிருஷ்ணர்.",
     "\"Partha\": son of Pritha. Pritha is another name of Kunti, Arjuna's mother. In the middle of the battlefield, Krishna calls a warrior by his mother's name."),
    ("g18_krishna_smile", "\"குருக்கள்.\" எதிரிகள் அல்ல. கௌரவர்கள் அல்ல. குரு வம்சத்தினர். அதாவது, இரு பக்கமும் ஒரே குடும்பம்.",
     "\"Kurus\": not enemies, not Kauravas, but the Kuru clan. Both sides, one family."),
    ("g18_krishna_smile", "அர்ஜுனனின் மனதில் இருந்த பாசத்தை, கிருஷ்ணர் வேண்டுமென்றே வெளியே கொண்டுவந்தார் என்று சில உரையாசிரியர்கள் விளக்குகிறார்கள். நோயைக் குணப்படுத்தும் முன், அதை வெளிப்படுத்த வேண்டும் அல்லவா?",
     "Some commentators explain that Krishna deliberately drew out the attachment in Arjuna's heart. Before a disease can be cured, it must be brought out, mustn't it?"),

    (H, "WHAT ARJUNA SAW"),
    ("g14_elders_ahead", "அர்ஜுனன் பார்த்தான். அங்கே எதிரிகள் தெரியவில்லை. தந்தையர். பாட்டனார்கள். ஆசிரியர்கள். தாய்மாமன்கள். சகோதரர்கள். மகன்கள். பேரன்கள். நண்பர்கள்.",
     "Arjuna looked. He saw no enemies. Fathers. Grandfathers. Teachers. Uncles. Brothers. Sons. Grandsons. Friends."),
    ("g14_elders_ahead", "இரு படைகளிலும் அவன் கண்டது, தன் சொந்த மக்களை மட்டுமே.",
     "In both armies he saw only his own people."),
    ("g15_trembling_hands", "அப்போது அவன் உடலில் நடந்ததை, கீதை மிகத் துல்லியமாகச் சொல்கிறது.",
     "The Gita describes exactly what happened to his body then."),
    ("g15_trembling_hands", "\"என் உடல் உறுப்புகள் தளர்கின்றன. வாய் உலர்கிறது. உடல் நடுங்குகிறது. மயிர் சிலிர்க்கிறது. காண்டீவம் கையிலிருந்து நழுவுகிறது. தோல் எரிகிறது. என்னால் நிற்கவும் முடியவில்லை. என் மனம் சுழல்கிறது.\"",
     "\"My limbs give way, my mouth is dry, my body trembles, my hair stands on end. The Gandiva slips from my hand, my skin burns. I cannot stand. My mind is reeling.\""),
    ("g15_trembling_hands", "இதைக் கேட்கும்போது உங்களுக்கு ஏதாவது நினைவுக்கு வருகிறதா? ஒரு தேர்வுக்கு முன், ஒரு நேர்காணலுக்கு முன், ஒரு பெரிய முடிவுக்கு முன், நம் உடலிலும் இதே அறிகுறிகள் தோன்றுகின்றன.",
     "Does this remind you of anything? Before an exam, an interview, a big decision, our bodies show the very same signs."),
    ("g15_trembling_hands", "பல நூற்றாண்டுகளுக்கு முன் சொல்லப்பட்ட ஒரு நூல், மனிதனின் மனப்பதற்றத்தை இவ்வளவு நுட்பமாக விவரிக்கிறது.",
     "A text told many centuries ago describes human anxiety this precisely."),
    ("g15_trembling_hands", "காண்டீவம். அக்னி தேவன் அர்ஜுனனுக்கு அளித்த தெய்வீக வில். எத்தனையோ போர்களை வென்ற அந்த வில், இன்று அவன் கையிலிருந்து நழுவுகிறது. உலகின் தலைசிறந்த வில்லாளி. ஆனால் இன்று, அவனால் நிற்கக் கூட முடியவில்லை.",
     "The Gandiva, the divine bow Agni gave Arjuna. The bow that won so many wars slips from his hand today. The world's greatest archer, and today he cannot even stand."),

    (H, "ARJUNA'S ARGUMENTS"),
    ("g16_arjuna_pleads", "பிறகு அர்ஜுனன் பேசத் தொடங்குகிறான். ஒவ்வொரு வாதமாக. \"கிருஷ்ணா, நான் வெற்றியை விரும்பவில்லை. அரசையும் இன்பங்களையும் விரும்பவில்லை. கோவிந்தா, அரசால் நமக்கு என்ன பயன்?\"",
     "Then Arjuna begins to speak, argument by argument. \"Krishna, I do not want victory, nor kingdom, nor pleasures. Govinda, what use is a kingdom to us?\""),
    ("g16_arjuna_pleads", "\"யாருக்காக நாம் அரசை விரும்பினோமோ, அவர்களே உயிரைத் துறக்க இங்கே நிற்கிறார்கள்.\"",
     "\"Those for whose sake we wanted a kingdom stand here, ready to give up their lives.\""),
    ("g16_arjuna_pleads", "\"மதுசூதனா, அவர்கள் என்னைக் கொன்றாலும், மூன்று உலகங்களின் அரசுக்காகக் கூட நான் இவர்களைக் கொல்ல மாட்டேன். இந்தப் பூமிக்காக எப்படிக் கொல்வேன்?\"",
     "\"Madhusudana, even if they kill me, I will not kill them, not even for the rule of the three worlds. How then for this earth?\""),
    ("g16_arjuna_pleads", "கவனித்தீர்களா? ஒவ்வொரு வாக்கியத்திலும், கிருஷ்ணரை ஒரு வெவ்வேறு பெயரால் அழைக்கிறான். கேசவா, கோவிந்தா, மதுசூதனா, ஜனார்த்தனா, மாதவா. ஒரு குழந்தை பெற்றோரிடம் கெஞ்சுவது போல.",
     "Did you notice? In each sentence he calls Krishna by a different name: Keshava, Govinda, Madhusudana, Janardana, Madhava. Like a child pleading with a parent."),
    ("g16_arjuna_pleads", "அவன் வாதம் இன்னும் ஆழமாகிறது. \"குலம் அழிந்தால், தொன்றுதொட்டு வரும் குல தர்மங்கள் அழியும். தர்மம் அழிந்தால், அதர்மம் முழுக் குலத்தையும் ஆட்கொள்ளும்.\"",
     "His argument goes deeper: \"When a clan is destroyed, its ancient dharmas perish. When dharma perishes, adharma overcomes the whole clan.\""),
    ("g16_arjuna_pleads", "\"ஐயோ! அரசு இன்பத்தின் மீதுள்ள ஆசையால், சொந்த மக்களைக் கொல்லத் துணிந்துவிட்டோமே!\"",
     "\"Alas! Out of greed for the pleasures of a kingdom, we have dared to kill our own people!\""),
    ("g16_arjuna_pleads", "கேட்கும்போது இந்த வாதங்கள் மிகவும் நியாயமாகத் தெரிகின்றன அல்லவா? இரக்கம். அமைதி. குடும்பப் பாசம். தர்மம். அப்படியென்றால், அர்ஜுனன் சொல்வது சரிதானா?",
     "These arguments sound very reasonable, don't they? Compassion. Peace. Family love. Dharma. Then is Arjuna right?"),
    ("g16_arjuna_pleads", "இந்தக் கேள்விக்குத்தான், அடுத்த பதினேழு அத்தியாயங்கள் பதில் சொல்கின்றன. கிருஷ்ணர் இந்த வாதங்களை எப்படிப் பார்த்தார் என்பதைக் கேட்டால், நீங்கள் ஆச்சரியப்படுவீர்கள்.",
     "The next seventeen chapters answer this question. You will be surprised to hear how Krishna saw these arguments."),

    (H, "THE BOW FALLS"),
    ("g17_arjuna_slumped", "கடைசி ஸ்லோகம். சஞ்சயன் சொல்கிறான்: \"இவ்வாறு சொல்லிவிட்டு, துயரத்தால் கலங்கிய மனத்துடன் அர்ஜுனன், அம்புகளுடன் வில்லைக் கீழே வைத்துவிட்டு, தேரின் இருக்கையில் அமர்ந்தான்.\"",
     "The last verse. Sanjaya says: \"Having spoken thus, his mind overwhelmed with grief, Arjuna cast down his bow and arrows and sat down in the chariot.\""),
    ("g08_chariot_silent", "போர்க்களத்தின் நடுவில், இரு பெரும் படைகளுக்கும் இடையே, உலகின் தலைசிறந்த வீரன் வில்லைக் கீழே வைத்து அமர்ந்திருக்கிறான். அவன் அருகில் கிருஷ்ணர். இன்னும் அமைதியாக.",
     "In the middle of the battlefield, between two great armies, the world's greatest warrior sits with his bow laid down. Beside him, Krishna, still silent."),
    ("g08_chariot_silent", "இந்த அத்தியாயத்தின் பெயர், அர்ஜுன விஷாத யோகம். விஷாதம் என்றால் துயரம். துயரத்துக்கு எப்படி யோகம் என்று பெயர் வந்தது?",
     "This chapter is called Arjuna Vishada Yoga. Vishada means grief. How can grief be called a yoga?"),
    ("g17_arjuna_slumped", "உரையாசிரியர்கள் இதற்கு ஒரு அழகான விளக்கம் தருகிறார்கள். அர்ஜுனனின் துயரம், அவனை உண்மையைத் தேட வைத்தது. \"எனக்குத் தெரியவில்லை\" என்று ஒப்புக்கொண்ட அந்த நொடியிலிருந்துதான், கீதையின் ஞானம் தொடங்குகிறது.",
     "Commentators give a beautiful explanation: Arjuna's grief made him seek the truth. The Gita's wisdom begins from the moment he admits, \"I do not know.\""),
    ("g17_arjuna_slumped", "நம் வாழ்க்கையிலும் அப்படித்தான். உடைந்துபோகும் அந்த நொடி, சில நேரங்களில், ஒரு தொடக்கமாகவும் இருக்கலாம்.",
     "So it is in our lives too. The moment we break can sometimes be a beginning."),

    (H, "CLOSING"),
    ("g18_krishna_smile", "அடுத்த அத்தியாயத்தில், கிருஷ்ணர் இறுதியாகப் பேசத் தொடங்குகிறார். ஆனால் அவர் பேசுவதற்கு முன் ஒன்று செய்தார். கீதை சொல்கிறது. அவர், புன்னகைத்தார்.",
     "In the next chapter, Krishna finally begins to speak. But before he speaks he does one thing. The Gita says: he smiled."),
    ("g18_krishna_smile", "துயரத்தில் மூழ்கியிருக்கும் நண்பனைப் பார்த்து, ஏன் புன்னகைத்தார்? அவர் சொன்ன முதல் வார்த்தைகள் என்ன? அடுத்த வீடியோவில், சாங்கிய யோகம். கீதையின் இதயம்.",
     "Why did he smile at a friend drowning in grief? What were his first words? In the next video: Sankhya Yoga, the heart of the Gita."),
    ("g08_chariot_silent", "கமெண்டில் சொல்லுங்கள். அர்ஜுனனின் இடத்தில் நீங்கள் இருந்திருந்தால், என்ன செய்திருப்பீர்கள்? இந்தத் தொடரின் பதினெட்டு வீடியோக்களையும் தவறவிடாதீர்கள்.",
     "Tell us in the comments: in Arjuna's place, what would you have done? Don't miss any of the eighteen videos in this series."),
    ("g01_kurukshetra", "ஸ்ரீ கிருஷ்ணார்ப்பணம். இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.",
     "Sri Krishnarpanam. For more temple histories, fascinating facts and truths… subscribe to our channel! Every temple has a story."),
]

DIR = "output/gita-01/"


def write():
    ta = ["# பகவத் கீதை அத்தியாயம் 1 — அர்ஜுன விஷாத யோகம் — narration (formal Tamil, Pallavi)",
          "Generated by tools/gita1_script.py from the user's script (respectful forms for Krishna and the elders).", ""]
    en = ["# Bhagavad Gita Chapter 1 – English subtitles (line-for-line)", ""]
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
    open(DIR + "gita01_tamil_script.md", "w", encoding="utf-8").write("\n".join(ta) + "\n")
    open(DIR + "gita01_english_subtitles.md", "w", encoding="utf-8").write("\n".join(en) + "\n")
    lines = [i for i in SCRIPT if i[0] != H]
    print(n, "scenes,", len(lines), "lines,", sum(len(re.sub(r"\[[^\]]*\]", "", t).split()) for _, t, _ in lines), "words")


if __name__ == "__main__":
    write()
