import json
B="D:/Claude Project/Perumal/"
C1=["The full answer is in the linked long video!","Do not miss it!"]; C2=["To keep learning temple stories like this, subscribe to our channel now!"]
EN={
"padmanabhaswamy-part1-short-1":[
 ["When we hear \"temple\", do we think only of prayers and prasadam?","But in Thiruvananthapuram, beneath one temple, there are six secret chambers!"],
 ["In 2011, the Supreme Court gave a strange order: \"What is inside?","First, make a list!\""],
 ["A seven-member team went down into the darkness, lamps in hand.","Every step echoed."],
 ["Suddenly, in the light of a lamp, something glinted.","Gold!","The whole chamber, gold!"],
 ["The team did not speak for several minutes."],
 ["But of the six chambers, in front of just one, everyone stopped dead."],
 ["They pushed.","They pulled.","That door did not budge a hair!"],
 ["What is behind that door?","Why did even the court stop it?"],
 ["One door, two cobras, no lock at all.","To this day, the mystery is unsolved."],
 C1,C2],
"padmanabhaswamy-part1-short-2":[
 ["Do you know the value of the treasure beneath one temple?","The media said: more than one lakh crore!"],
 ["A lamp in the dark.","In its light, something glinted.","It was a golden chain, eighteen feet long!"],
 ["A layer of gold weighing five hundred kilos!","Sack after sack of gold coins!"],
 ["News reports say some are two thousand years old."],
 ["A golden coconut shell set with rubies!","Crowns set with diamonds and emeralds!"],
 ["Every item was weighed and photographed.","Days turned into weeks."],
 ["But whose wealth is all this?","The royal family said: \"This is not our wealth.","It is Padmanabha's property.","We are mere guardians!\""],
 ["This value is not an official figure.","The true value has still not come out."],
 ["Where did so much wealth come from?","Who gave it?"],
 ["There is an even bigger mystery.","Of the six chambers, one could not be opened by anyone!"],
 C1,C2],
"padmanabhaswamy-part1-short-3":[
 ["No lock.","No latch.","Not even a screw is visible.","Yet one door never opened!"],
 ["The seven-member team walked towards chamber B of the Padmanabhaswamy temple."],
 ["First, an iron-bar gate.","They opened it.","Inside, more darkness, more silence."],
 ["Next, a wooden door.","They opened that too.","Everyone could hear their own heartbeat."],
 ["The third door was made of iron.","They pushed.","They pulled.","It did not budge a hair!"],
 ["On that door, the figures of two cobras!"],
 ["So what closed it?","Who closed it?","When?"],
 ["The team considered breaking the door.","News reports say they even planned to call a lock expert."],
 ["But before that, the Supreme Court ordered: \"Opening chamber B is stayed until further orders!\""],
 ["The door that stayed shut that day has not been opened to this day."],
 C1,C2],
"padmanabhaswamy-part2-short-1":[
 ["A door.","No lock.","No latch.","Yet it cannot be opened!"],
 ["This is chamber B of the Padmanabhaswamy temple.","In that darkness, one lamp burns without a flicker."],
 ["So what closed this door?","Not iron, says temple tradition!"],
 ["In 2011, a devaprasnam was performed.","Reports say it declared: \"That chamber is sacred and must not be opened.\""],
 ["Then a rumour spread: a curse!","But there is no evidence for it."],
 ["Another twist.","Everyone thought this chamber had never been opened.","But the old records tell a different story!"],
 ["The court's lawyer showed a record.","The royal family denied it.","One door, two accounts!"],
 ["In 2020, the Supreme Court gave its verdict.","Yet that door still stands in silence."],
 ["Today, three secrets will come out.","The first is this door!"],
 C1,C2],
"padmanabhaswamy-part2-short-2":[
 ["Twice a year, an entire airport is closed for a few hours!","Do you know for whom?"],
 ["In Thiruvananthapuram, planes wait.","On the runway, a procession with torches!"],
 ["Walking in front, sword in hand, is the head of the royal family!"],
 ["There is no title of king.","But the duty of \"the Lord's servant\" continues even today."],
 ["This is no fairy tale.","It is daily news!"],
 ["Another wonder.","Once every six years, a hundred thousand lamps glow in this temple."],
 ["They say that twice a year, at sunset, light shoots straight through the tower gates towards the sanctum!"],
 ["The root of all this is one decision a king took in 1750."],
 ["Kings of that age gave the Lord gold equal to their own weight!"],
 ["But that one decision changed history.","What was that decision?"],
 C1,C2],
"padmanabhaswamy-part2-short-3":[
 ["A vegetarian crocodile!","\"A crocodile, and vegetarian?","I can't believe it!\"","you will say.","But this is a story of faith!"],
 ["In the north, in Kasaragod, there is a lake.","In its middle stands the Ananthapura lake temple."],
 ["Tradition says this is the original seat of Padmanabhaswamy."],
 ["There lived a crocodile named Babiya."],
 ["It is believed to have eaten only the rice prasadam given by the priests!"],
 ["When it passed away in 2022, devotees wept."],
 ["This is faith.","Science does not answer this."],
 ["But this lake temple and the treasure temple of Thiruvananthapuram share a link."],
 ["That link begins with a serpent."],
 ["What does that serpent guard?","Its very name is the name of this city!"],
 C1,C2],
}
S=json.load(open(B+"short_sentences.json",encoding="utf8"))
for slug,en in EN.items():
    assert [len(x) for x in en]==[len(x) for x in S[slug]],(slug,[len(x) for x in en],[len(x) for x in S[slug]])
    json.dump(en,open(B+slug+"/en_short.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
print("en ok")
