# -*- coding: utf-8 -*-
r"""41 days x (one 5-min long video + one teaser Short). Day 1 = 16 Nov 2026 ... Day 41 = 26 Dec; Mandala Pooja 27 Dec.
Visual style = THANJAVUR PAINTING (user 2026-11-18). Run:  .venv\Scripts\python tools\ayyappan_daily_plan.py
Writes D:\Claude Project\Ayyappan\DAILY41\PLAN.md, FLOW_PROMPTS_ALL.md, flow_prompts.json
Short = teaser (question + cliffhanger, never the answer) using the long video's pictures cropped 9:16 plus one vertical cover."""
import datetime, json, os
OUT = r"D:\Claude Project\Ayyappan\DAILY41"
START = datetime.date(2026, 11, 16)
THANJ = ("No watermark. Traditional Thanjavur (Tanjore) painting style: flat opaque rich colours with bold dark outlines, rounded "
         "serene faces with large almond eyes, raised gold-foil gesso relief on crowns, jewellery and arches, inlaid ruby and emerald "
         "gem accents, ornate gold arched mandapam frame with draped curtains, deep red or teal-green background, frontal "
         "symmetrical devotional composition, no photographic perspective, no text, no letters")
REFS = {
 "REF-M": "Young Manikandan, age 12, gentle radiant boy prince, small gold bell at his neck, sandal mark, simple royal silk, soft halo.",
 "REF-A": "Lord Ayyappa seated in yoga pose (yogapattam band across knees), chin-mudra hand, gold crown and bell necklace, deep blue-black skin, halo, framed by an ornate gold arch.",
 "REF-T": "A large powerful tiger with gold-outlined stripes, calm and noble, standing in profile.",
 "REF-MH": "Mahishi, a buffalo-headed demoness with curved horns, red eyes, dark body, gold armlets, fierce but stylised.",
 "REF-K": "King Rajasekhara of Pandalam, dignified, gold crown, moustache, rich red and gold royal robes.",
}
# (title_ta, title_en, label, [8 scenes]); label: P Purana, T temple tradition, B devotees' belief, H history, G guide
D = [
("சாமியே சரணம் — மாலை அணியும் முதல் நாள்", "Swamiye Saranam: the first day of the mala", "G", [
 "Devotee in black dhoti kneeling before a guru swami who places a tulasi mala at his neck, oil lamp in front, Ayyappa picture behind.",
 "Close view of a hand holding the Ayyappa locket on a tulasi mala, lamp flames and flower petals.",
 "A group of devotees in black walking barefoot at dawn on a forest road, folding hands.",
 "Lord Ayyappa on a golden throne with the sanctum lamps lit (REF-A style), devotees bowing below.",
 "Two devotees greeting each other with folded hands, village temple background.",
 "A devotee bathing in a river before dawn, lamp and sandal paste on the bank.",
 "A home puja corner with an Ayyappa picture, lamp, vibhuti and flowers.",
 "Sabarimala hilltop shrine far away on a mountain, golden sunrise, path of pilgrims winding up."]),
("மகிஷியின் வரம்", "Mahishi's boon", "P", [
 "REF-MH style: Mahishi standing in a dark forest, storm clouds, stylised menace.",
 "Mahishi seated in penance on a rock with eyes closed, ring of fire around her.",
 "Four-faced Brahma appearing in a lotus of light before Mahishi's penance.",
 "Mahishi receiving the boon, a hand of blessing from Brahma, golden rays.",
 "Goddess Durga slaying Mahishasura, the buffalo demon falling, lion beside her.",
 "Mahishi with her demon army marching toward the heavens.",
 "Devas fleeing a shining celestial city, Indra at the front.",
 "Devas bowing before Vishnu and Shiva seeking help, lotus and Kailasa in the background."]),
("மோகினியும் சிவனும் — ஹரிஹரபுத்திரன்", "Mohini, Shiva and Hariharaputra", "P", [
 "The churning of the milk ocean, Mount Mandara, serpent Vasuki, devas and asuras pulling.",
 "Dhanvantari rising with the pot of nectar, gold light.",
 "Vishnu as the enchanting Mohini holding the nectar pot, graceful stance, flowers.",
 "Shiva seated on Kailasa looking at Mohini in wonder, crescent moon in his hair.",
 "Shiva and Mohini together in a divine forest garden, gold flowers.",
 "A radiant newborn with a gold bell at his neck glowing between two divine hands of light.",
 "Devas showering flowers from the sky on the divine child.",
 "Shiva blessing the child, a bell necklace in his hand, the Pampa river below."]),
("பம்பை நதிக்கரையில் ஒரு குழந்தை", "A baby on the banks of the Pampa", "P", [
 "A baby with a gold bell on a bed of leaves on the Pampa bank, forest and mountain behind.",
 "King Rajasekhara (REF-K) hunting with his men in the Western Ghats forest, horses and bows.",
 "The king hearing a baby's cry and turning toward the river, birds flying up.",
 "The king kneeling and gazing at the glowing baby, bell glinting.",
 "A sage appearing, hand raised in blessing, telling the king the child is divine.",
 "The king carrying the baby gently, soldiers bowing behind him.",
 "The queen of Pandalam welcoming the baby at the palace door, lamps and flowers.",
 "Pandalam palace with citizens celebrating, drums, flags and gold arches."]),
("மணிகண்டனின் குருகுலம்", "Manikandan's gurukulam", "T", [
 "Manikandan as a young boy (REF-M) playing in the palace garden with children.",
 "The king and queen watching the child grow, proud, gold palace pillars.",
 "Manikandan walking with a teacher to a forest gurukulam, palm-leaf bundle in hand.",
 "Manikandan studying under a guru beneath a banyan tree, students seated in rows.",
 "The guru amazed as the boy knows the lesson before it is taught.",
 "Archery lesson, the boy aiming a bow, target glowing, guru watching.",
 "The guru's mute son touching Manikandan's hand and beginning to speak, family in awe.",
 "The guru bowing before the boy with folded hands, the boy smiling, gold halo."]),
("ராணியின் நோயும் மந்திரியின் சதியும்", "The queen's illness and the minister's plot", "T", [
 "The royal family celebrating the birth of the queen's own son in the palace.",
 "The scheming minister whispering to the queen, shadows and a dark curtain.",
 "The queen lying in bed with pretended pain, maids around, lamps dim.",
 "Royal physicians bowing in despair before the king, medicine pots.",
 "The minister bribing the physician, coins and a scroll, shadowy.",
 "The king worried, head bowed, on his throne with the court silent.",
 "The physician declaring the only cure is a tigress's milk, court shocked.",
 "Manikandan stepping forward, calm, offering to bring the milk, folded hands."]),
("புலிப்பால் தேடி காட்டுக்குள்", "Into the forest for the tiger's milk", "T", [
 "Manikandan leaving the palace at dawn, the royal family sorrowing, the king in tears.",
 "A small bundle of food and a gold bell tied on a staff.",
 "Manikandan walking into a dense Western Ghats forest, giant trees, mist.",
 "Lord Shiva as a sage in the forest blessing the boy, tiger-skin seat.",
 "Elephants, deer and peacocks gathering to watch the boy, stylised forest animals.",
 "Devas disguised as tigers and tigresses, gold stripes, watching the boy in the forest.",
 "A dark shadow of the buffalo demoness on the horizon, dark sky.",
 "Mahishi's army descending the hill, spears and banners, black smoke."]),
("அழுதை நதிக்கரைப் போர்", "The battle at the Azhutha river", "T", [
 "Manikandan facing Mahishi's army at the river, calm and glowing.",
 "Mahishi charging with horns lowered, cloud of dust, stylised war.",
 "Manikandan lifting Mahishi high into the sky with one hand, divine light.",
 "Mahishi hurled to the earth, mountain shaking, devas watching.",
 "Manikandan dancing on Mahishi, gems scattered, fierce joy.",
 "Mahishi in her final moment, light rising from her body, awe.",
 "Devas showering flowers on Manikandan from the heavens.",
 "The Azhutha river flowing through green hills, stones along its bank."]),
("அழுதை மலையும் கல்லிடும் குன்றும்", "The Azhutha hill and the stone-throwing hill", "B", [
 "Pilgrims at the foot of the Azhutha hill picking up small stones, devotional faces.",
 "A pilgrim carrying a river stone up a steep forest path, others following.",
 "A heap of stones at the Kallidum Kunnu, pilgrims placing stones, folded hands.",
 "Pilgrims bathing in the Azhutha river in early light, bells ringing.",
 "A village woman handing a devotee a lemon and a small bundle for the journey.",
 "Mahishi's fallen figure turning to stone on the hillside, light above.",
 "Manikandan seated on a rock watching the sunset on the hills, serene.",
 "A line of pilgrims climbing the Azhutha slope under a red evening sky."]),
("லீலாவதி — மாளிகைப்புறத்து அம்மன்", "Leelavathi and Malikappurathamma", "T", [
 "A beautiful woman rising from the fallen demoness's body, gold light and flowers.",
 "Leelavathi bowing before Manikandan, folded hands, tears.",
 "Leelavathi explaining her curse, shown as a cloud of smoke around her.",
 "Manikandan raising a hand in blessing, her curse lifted.",
 "Leelavathi asking to marry him, his gentle refusal, calm gesture.",
 "Manikandan promising a year when no first-time pilgrim comes, a lamp between them.",
 "The goddess's shrine near the Sabarimala hill, small gold gopuram, devotees offering turmeric.",
 "Malikappurathamma sitting on a lion, gold crown, waiting, lamp in hand."]),
("புலியின் மேல் அரண்மனைக்கு", "Back to the palace on a tiger", "T", [
 "Manikandan riding a tiger (REF-T) out of the forest, a pack of tigers behind him.",
 "Villagers fleeing and amazed as the tigers walk toward the palace road.",
 "The minister and the queen terrified at the gate, gold gate closing.",
 "King Rajasekhara running to greet the boy, tears and awe.",
 "The king bowing before Manikandan, folded hands, begging forgiveness.",
 "The queen falling at his feet, the plot shown as a dark cloud lifting.",
 "The tigresses turning back into devas, light bursting.",
 "Manikandan on the royal throne with a gentle smile, palace bowing."]),
("அம்பு விழுந்த இடத்தில் கோயில்", "A temple where the arrow falls", "T", [
 "Manikandan telling the king he came to end Mahishi and must return to his place.",
 "The king's heart breaking, begging him to stay, tears.",
 "Manikandan promising darshan if a temple is built where his arrow falls.",
 "Manikandan shooting a golden arrow into the sky, the arrow trailing light.",
 "The arrow landing on a green hilltop in the Western Ghats, marking the spot.",
 "Manikandan fading into golden light, blessing the king.",
 "The king kneeling at the spot and starting the temple, craftsmen with stones.",
 "Devotees staring at the hill where the temple will rise, lamp lit."]),
("பரசுராமர் கட்டிய சபரிமலை", "Parasurama builds Sabarimala", "T", [
 "Parasurama standing with an axe on the sea shore, the Kerala land rising.",
 "Parasurama praying to Lord Ayyappa, golden light above.",
 "Parasurama carving the idol of Ayyappa from stone, gold sparks.",
 "Parasurama installing the idol in the sanctum, bells and chant.",
 "The Pandalam king arriving at the hill with his ministers to see the idol.",
 "The Makara Sankranti lamp lit for the first time, bright sky.",
 "Forest tribes watching the ritual, tribal costumes, stylised.",
 "The completed hill temple with a golden roof and eighteen holy steps."]),
("சபரியின் காத்திருப்பு — ஏன் சபரிமலை?", "Sabari's wait: why Sabarimala?", "T", [
 "An old tribal woman Sabari sweeping a forest path for Rama, jungle behind.",
 "Sabari tasting wild berries to find the sweetest, baskets full.",
 "Rama and Lakshmana arriving at her hut, tired, afternoon light.",
 "Sabari offering berries to Rama, who accepts with a smile.",
 "Sabari ascending to heaven in golden light.",
 "A forest hill with tall trees and a river named in her memory, mist.",
 "Pilgrims looking at the hill from afar with folded hands.",
 "The Sabarimala hill at dawn with a golden halo, calm sky."]),
("வாவர் — ஐயப்பனின் நண்பர்", "Vavar, Ayyappa's friend", "T", [
 "A bold sea warrior Vavar with a curved sword on a ship at sea, sails, waves.",
 "Vavar landing near Erumeli with his men, forest and river shore.",
 "Vavar meeting Manikandan on the forest path, a tense meeting.",
 "A duel stopped as Vavar feels Manikandan's divine strength.",
 "Vavar bowing with folded hands, becoming his friend, gold light.",
 "Manikandan and Vavar walking side by side through the forest as friends.",
 "Vavar leading beside Manikandan's army, loyal, sword raised.",
 "Vavar's shrine near the 18 steps, a simple tomb with green cloth and a lamp."]),
("எருமேலி பேட்டை துள்ளல்", "Erumeli Petta Thullal", "B", [
 "Pilgrims painted in colours dancing on the Erumeli street, bows and arrows in hand.",
 "A group dancing with leaves on their heads, drums and joyous faces.",
 "Two groups of pilgrims dancing in turn, one for Ayyappa and one for Vavar.",
 "The Vavar mosque at Erumeli seen from the street, green flag, pilgrims bowing.",
 "Pilgrims walking the road with irumudi on their heads, forest ahead.",
 "A small shrine for Vavar with flowers and incense, devotees at the door.",
 "A night festival with lamps reflected in the pilgrims' eyes.",
 "Pilgrims stepping into the forest at dawn after the dance, mist and road."]),
("கடுத்த சுவாமி", "Kadutha Swami", "T", [
 "Kadutha, a powerful Ayyappa devotee with an iron staff on a forest path.",
 "Kadutha being given a sacred sword by Ayyappa, golden light.",
 "Kadutha protecting pilgrims from wild beasts, tigers watching quietly.",
 "Kadutha standing as the guardian at the temple gate.",
 "A small shrine for Kadutha in the forest with oil lamps.",
 "Pilgrims bowing at Kadutha's shrine, folded hands, marigold garlands.",
 "Kadutha and Karuppan guarding the sanctum gate on the left and right.",
 "A pilgrim offering a coin and camphor at Kadutha's shrine, soft light."]),
("கருப்பன் சுவாமியும் பதினெட்டாம் படியும்", "Karuppan Swami and the eighteenth step", "B", [
 "A dark, strong guardian Karuppan Swami with a sickle, standing on the steps.",
 "The 18 steps of Sabarimala painted in gold on the hillside, red cloth.",
 "A pilgrim touching the first step with his forehead, bowing.",
 "Pilgrims breaking coconuts at the foot of the steps, camphor flames.",
 "Pilgrims ascending the steps one by one with the irumudi on their heads.",
 "Karuppan's shrine beside the steps, small lamps and garlands.",
 "The temple's golden roof glowing above the top step, bells ringing.",
 "A pilgrim stepping off the steps, tears of joy, folded hands, sunlight."]),
("பம்பை — புனித நதி", "The Pampa river", "B", [
 "The Pampa river flowing through green hills at dawn, mist.",
 "Pilgrims bathing in the Pampa and floating lamps on the water.",
 "A pilgrim offering rice balls for ancestors on the river bank.",
 "Pampa Ganapathi shrine near the bank, elephant-headed god, gold arch.",
 "Sabari's penance place near the Pampa, a mud hut, lamps.",
 "Boys diving in the river for a coin, laughter, bright sky.",
 "A mother helping her child fold hands at the river, devotion.",
 "Pilgrims leaving the river with lamps, going up the hill."]),
("நீலிமலை, அப்பாச்சிமேடு", "Neelimala and Appachimedu", "B", [
 "The steep Neelimala ascent, pilgrims climbing with bundles, forest path.",
 "A tired pilgrim being helped by a fellow pilgrim, tender expression.",
 "The Appachimedu valley with a ritual offering of rice.",
 "Children tossing a rice ball into the valley with folded hands.",
 "A resting spot with pilgrims singing, lamps lit.",
 "A group of pilgrims climbing in rain, wet cloth and drums.",
 "A steep slope with a rope helping pilgrims, devotion on faces.",
 "The first glimpse of Sabarimala hill from Neelimala, a golden sunrise."]),
("சரம்குத்தி", "Saramkuthi", "B", [
 "Pilgrims placing arrows at a tree at Saramkuthi, folded hands.",
 "A tall tree covered in arrows, small camphor flames on stones.",
 "First-time pilgrims (Kanni Ayyappas) hanging an arrow, shy smiles.",
 "Malikappurathamma's procession with lamps and elephants, returning.",
 "A boy pilgrim in black placing an arrow, gold light on his face.",
 "Priests chanting near the tree, bells.",
 "Ayyappa's procession parading near Saramkuthi, gold elephants and banners.",
 "A long line of pilgrims walking the last stretch toward the temple."]),
("கரிமலையின் ஏழு மலைகள்", "The seven hills of Karimala", "B", [
 "Seven dark hills in a row under a red sky, stylised, gold outlines.",
 "A pilgrim crossing the Karimala path, bamboo bridges and rocks.",
 "A stream at Karimala with pilgrims bathing, cool breeze.",
 "A pilgrim on the Karimala summit seeing the whole valley, hands raised.",
 "Pilgrims resting under a banyan tree sharing food, simple faces.",
 "Elephants watching from the forest, stylised, gold outline.",
 "A wooden signpost on the forest path, lamps.",
 "Descending the Karimala at sunset under a deep orange sky."]),
("இருமுடி — உள்ளே என்ன?", "The irumudi: what is inside", "G", [
 "A guru swami tying the two-compartment irumudi cloth bundle, devotees around.",
 "The front compartment with ghee coconut and offerings, a gold lamp beside it.",
 "The rear compartment with food for the journey, turmeric and flowers.",
 "A devotee lifting the irumudi on his head with a prayer, eyes closed.",
 "A family seeing off a devotee with a lamp and tilak, tender.",
 "The ghee coconut being cracked open, golden ghee flowing.",
 "A line of devotees with irumudi on heads walking a forest road.",
 "A sunrise behind devotees bearing irumudi, silhouettes outlined in gold."]),
("பதினெட்டு படிகளின் ரகசியம்", "The secret of the eighteen steps", "T", [
 "The eighteen steps painted gold, each glowing differently.",
 "Five sense symbols (eye, ear, nose, tongue, skin) around the first five steps, stylised.",
 "Symbols of eight passions, three qualities, knowledge and ignorance along the steps.",
 "A pilgrim bowing at the steps before climbing, forehead to the stone.",
 "A priest breaking coconuts at the steps, camphor flames, bells.",
 "A devotee climbing the steps with the irumudi, face calm and joyful.",
 "At the top, a view of the golden sanctum with a glowing arch.",
 "Pilgrims walking down after darshan, glowing faces, sunlight."]),
("நெய் அபிஷேகம்", "The ghee abhishekam", "B", [
 "A devotee carrying a ghee coconut up the steps, careful hands.",
 "Ghee being poured into a large vessel in front of the sanctum.",
 "The priest pouring ghee over the Ayyappa idol in golden light.",
 "Pilgrims waiting in a long line with ghee coconuts, patient.",
 "A ghee lamp flame as a symbol of the soul meeting God, stylised lamp.",
 "A coconut shell burning in the fire, smoke rising.",
 "A small packet of prasadam handed back to the devotee.",
 "A family eating prasadam together at sunset, gold plates."]),
("ஹரிவராசனம்", "Harivarasanam", "H", [
 "The temple at night with lamps lowered, deep blue sky and stars.",
 "The priest closing the sanctum door as the lullaby begins.",
 "Pilgrims singing softly with folded hands, many faces.",
 "A scholar writing the verses on a palm leaf by lamplight.",
 "An old gramophone with a record, stylised, warm light.",
 "The priest switching off the lamps one by one, a single lamp left.",
 "Ayyappa in yoga pose in the sanctum, lamp glow.",
 "Night stars above the hill temple, a tiny gold lamp."]),
("குளத்துப்புழை பாலகன்", "The child of Kulathupuzha", "T", [
 "A small boy Ayyappa on a riverbank with fishes jumping.",
 "The Kulathupuzha river with a temple on its bank, green hills.",
 "The boy Ayyappa with fish gathering round, light on the water.",
 "Devotees feeding fish with offerings, bright river.",
 "A small temple idol, gold arch, flowers.",
 "A mother with child folding hands, serene.",
 "A priest offering flowers in a tiny temple.",
 "A rainy evening at the temple with lamps in the rain."]),
("ஆரியங்காவு — இளைஞன் ஐயப்பன்", "Aryankavu: the youthful Ayyappa", "T", [
 "A youthful Ayyappa in royal garments, standing, calm.",
 "A Tamil bride Pushkala with a jasmine garland, gold jewellery.",
 "Ayyappa and Pushkala's wedding in a Tamil-style mandapam, flowers.",
 "Saurashtra weavers offering silk, bright cloth.",
 "A temple in the Aryankavu pass with a mountain path, mist.",
 "A decorated bullock cart with marigolds, a wedding procession.",
 "Priests performing the wedding ritual, fire and chanting.",
 "A devotee offering a jasmine garland at the shrine, gentle."]),
("அச்சன்கோவில் — அரசன் ஐயப்பன்", "Achankovil: the king Ayyappa", "T", [
 "Ayyappa as a king with his two consorts Poorna and Pushkala, gold throne.",
 "The Achankovil river with a dark green forest and a temple.",
 "The temple idol of Ayyappa with a bow, gold arch.",
 "Ayyappa with a sacred snake, calm, protecting devotees.",
 "Devotees receiving sacred soil from the temple, trusting hands.",
 "The forest god in royal robes with a gold sword.",
 "A family worshipping at the Achankovil door, folded hands.",
 "Soft sunrise over the Achankovil valley and the temple's gold roof."]),
("பந்தளம் அரண்மனை", "Pandalam palace", "H", [
 "The Pandalam palace by the river, tiled roofs, red walls.",
 "The royal family of Pandalam with the sacred jewel chest, gold jewellery shown.",
 "A procession leaving Pandalam with the chest on a pole, drums and umbrellas.",
 "Bearers carrying the golden chest along a forest road, red banners.",
 "A Garuda circling above the procession (belief), golden bird in the sky.",
 "Pilgrims bowing along the road as the chest passes, folded hands.",
 "The procession arriving at Sabarimala, lamps and pilgrims.",
 "The jewels dressed on Ayyappa at dusk, golden glow."]),
("மகரவிளக்கு", "Makaravilakku", "B", [
 "Ponnambalamedu hill at dusk with a tiny flame rising from the horizon.",
 "Crowds waiting on a hill slope with folded hands, expectant faces.",
 "The Makara Jyothi star glowing in the sky above the hill, gold rays.",
 "Pilgrims chanting with raised hands, tears.",
 "Tribal families lighting the lamp on the hill (tradition).",
 "A glowing star above the sanctum, devotion.",
 "A child lifted on a father's shoulder to see the light, joy.",
 "A night sky full of lamps on the hill, golden and red."]),
("நிலக்கல் கோயில்", "The Nilakkal temples", "H", [
 "A small stone Shiva temple at Nilakkal, banyan tree beside, mist.",
 "An old Vishnu temple in the forest, gold lamp inside.",
 "Pilgrims stopping at Nilakkal to rest, lamps.",
 "A simple stylised church nearby, harmony of faiths.",
 "A forest road with elephants crossing, pilgrims waiting calmly.",
 "A line of vehicles with pilgrims' flags, hills behind.",
 "Priests offering prasadam at Nilakkal, steaming rice.",
 "Nilakkal in the evening glow, calm sky."]),
("பம்பா கணபதி", "Pampa Ganapathi", "B", [
 "A large Ganesha idol near the Pampa river, red cloth, flowers.",
 "A pilgrim breaking a coconut at the Ganesha shrine, camphor.",
 "A priest tying a sacred thread on the pilgrim's wrist, soft light.",
 "Pilgrims taking their first step of the climb after the prayer.",
 "Elephant statues at the temple entrance, gold outline.",
 "Children offering sugar-cane to the idol, smiles.",
 "A traditional lamp lit by a mother near the Pampa.",
 "A stream of pilgrims flowing toward the hill, sun low."]),
("மரக்கூட்டம்", "Marakkoottam", "B", [
 "A lone tall tree at Marakkoottam with prayer cloth tied to its branches.",
 "Pilgrims resting beneath the tree, humble faces.",
 "The tree catching sunrise, gold light on leaves.",
 "A pilgrim tying a red cloth to the tree, a quiet vow.",
 "Rows of pilgrims walking uphill below the tree, bells.",
 "The first glimpse of the sanctum's gold roof from the tree, awe.",
 "An old pilgrim sitting beside the tree telling stories to children.",
 "Dusk over the hill and the tree silhouette in gold."]),
("மாளிகைப்புறத்தம்மனின் காத்திருப்பு", "Malikappurathamma's wait", "B", [
 "Malikappurathamma seated on a lion, a gentle goddess with a gold crown.",
 "The goddess's elephant-borne procession, lamps and drums.",
 "She stands waiting, looking down the hill road, lamp in hand.",
 "A pilgrim bowing at her shrine, turmeric on his hands.",
 "Priests offering turmeric and sandal to the goddess.",
 "A child offering a flower to her, smiling.",
 "A line of devotees receiving prasadam near her shrine.",
 "Night, one lamp burning at the goddess's feet, quiet."]),
("ஐயப்பனின் யோக முத்திரை", "Ayyappa's yoga posture", "T", [
 "Lord Ayyappa in yogapattasana, gold band across knees, calm eyes.",
 "Ayyappa's right hand in chin-mudra, close view, gold light.",
 "The golden bell at his neck, close view, gleaming.",
 "Ayyappa's face with a gentle smile, crown and halo.",
 "A priest decorating Ayyappa with sandal paste, steady hands.",
 "A holy mandala behind the deity, geometric gold lines.",
 "Devotees watching through the golden door, wonder.",
 "Ayyappa seated with a tiger and an elephant on both sides, serene."]),
("ஏன் கருப்பு உடை? ஏன் 'சாமி'?", "Why black? Why Swami?", "G", [
 "A devotee in a black dhoti looking at his reflection, gentle face.",
 "A group of pilgrims in black in a line, no distinction between them.",
 "A rich man and a poor man both in black walking together.",
 "A temple street where strangers greet each other with folded hands.",
 "A child in black with a tiny mala, proud.",
 "A father and son walking barefoot together, sun rising.",
 "Shani (Saturn) in stylised form, dark figure with a crow (tradition), calm.",
 "Ayyappa blessing devotees, golden light."]),
("தங்க அங்கி", "The golden robe", "H", [
 "A gold robe (Thanka Anki) displayed on a platform, glittering.",
 "The Maharaja of Travancore donating the robe in 1973, royal court.",
 "A procession carrying the robe, elephants and drums.",
 "The robe being brought to the temple in a decorated chest, red cloth.",
 "The priest dressing the deity with the robe, glowing.",
 "Pilgrims gazing at the golden Ayyappa, hands raised.",
 "Mandala Pooja crowds with oil lamps.",
 "Night view of the robed deity under lamp glow."]),
("திரும்பும் பாதை — தத்வமஸி", "The way back: Tat Tvam Asi", "G", [
 "A pilgrim at the top of the steps looking at the deity, silent.",
 "Eyes closed, a pilgrim whispering a prayer, gold light.",
 "A pilgrim seeing himself in Ayyappa's face, stylised mirror effect.",
 "The glowing arch above the sanctum, no text.",
 "A pilgrim walking down the hill with a quiet smile.",
 "Pilgrims removing the black dress at home, family waiting at the door.",
 "A mother hugging her returned son, emotional.",
 "A devotee lighting a lamp in his home shrine, peace."]),
("மண்டல பூஜை முன்தினம்", "The eve of Mandala Pooja", "H", [
 "A temple full of lamps on the eve, evening sky.",
 "The priest preparing the golden robe in the sanctum.",
 "Pilgrims lining up through the night, calm faces.",
 "Mandala Pooja morning, sun rising over the golden roof.",
 "The robed Ayyappa shining, silence.",
 "A devotee finishing his 41 days with tears and folded hands.",
 "Hundreds of devotees chanting together with raised hands.",
 "The temple closing for the day with a last lamp, stars above."]),
("விரத நிறைவு — 41ஆம் நாள்", "Day 41: the vow completes", "G", [
 "A devotee lighting the last lamp of the 41 days.", "Family greeting the devotee at home.", "The mala resting before the Ayyappa picture.",
 "A devotee sharing prasadam with neighbours.", "A devotee looking at the hill in the distance, peaceful.", "Children in black dancing at a bhajan.",
 "Ayyappa smiling in his arch.", "Dawn over the temple with a glowing sky."]),
]
assert len(D) == 41


def main():
    os.makedirs(OUT, exist_ok=True)
    plan = ["# Ayyappan 41 days: one 5-minute long video + one teaser Short per day (Thanjavur painting style)", "",
            "Day 1 = 16 Nov 2026 ... Day 41 = 26 Dec; Mandala Pooja 27 Dec. Labels: P Purana, T temple tradition, B devotees' belief, H history, G guide.",
            "Every Short is a teaser (question + clue + cliffhanger, never the answer) and ends 'full video linked below'.", "",
            "| Day | Date | Label | Tamil title | English |", "|---|---|---|---|---|"]
    allp, rows = [], []
    for i, (ta, en, tag, sc) in enumerate(D, 1):
        assert len(sc) == 8, (i, len(sc))
        d = START + datetime.timedelta(days=i - 1)
        plan.append(f"| {i} | {d:%d %b} | {tag} | {ta} | {en} |")
        rows += [f"\n## Day {i} - {ta} ({en}) - {d:%d %b}\n", "| Save as | Prompt |", "|---|---|"]
        for k, s in enumerate(sc, 1):
            name = f"d{i:02d}_s{k}"
            p = f"{THANJ}, 16:9. Scene: {s}"
            rows.append(f"| `{name}.jpg` | {p} |")
            allp.append({"day": i, "file": name + ".jpg", "prompt": p})
        cover = (f"{THANJ}, 9:16 vertical Short cover, one close subject in the centre with empty space at the bottom for text. "
                 f"Scene: {sc[3]} Extreme close-up, vivid gold and red.")
        rows.append(f"| `d{i:02d}_cover.jpg` (Short cover 9:16) | {cover} |")
        allp.append({"day": i, "file": f"d{i:02d}_cover.jpg", "prompt": cover})
    refs = ["# Flow prompts - all 41 days (long video + Short) - THANJAVUR PAINTING style", "",
            "Paste each prompt as is. Make the five REFERENCE images first and attach them as ingredients when that character appears.",
            "Per day: 8 pictures for the long video + 1 vertical cover for the Short (the Short body reuses the long video's pictures, cropped 9:16). "
            "41 x 9 = 369 pictures; Flow free quota is 40 a day.", "",
            "## Reference images (make first)", ""]
    refs += [f"- **{k}** (`{k.lower()}.jpg`): {THANJ}, 16:9. Scene: {v}" for k, v in REFS.items()]
    open(os.path.join(OUT, "PLAN.md"), "w", encoding="utf-8").write("\n".join(plan) + "\n")
    open(os.path.join(OUT, "FLOW_PROMPTS_ALL.md"), "w", encoding="utf-8").write("\n".join(refs + rows) + "\n")
    print(len(D), "days", len(allp), "prompts ->", OUT)


if __name__ == "__main__":
    main()
