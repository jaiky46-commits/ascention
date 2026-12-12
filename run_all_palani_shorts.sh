cd /c/Users/Radhika/Mana_Vizhippunarvu
export PYTHONUTF8=1
for i in 1 2 3 4; do
  if [ -f "D:/Claude Project/Ascension/palani-part1-short-$i/palani-part1-short-$i.mp4" ]; then echo skip $i; continue; fi
  .venv/Scripts/python.exe tools/palani_short.py palani-part1-short-$i 2>&1 | tail -3
  date
done
echo ALLDONE
