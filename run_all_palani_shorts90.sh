cd /c/Users/Radhika/Mana_Vizhippunarvu
export PYTHONUTF8=1
for i in 1 2 3 4; do
  for try in 1 2 3; do
    .venv/Scripts/python.exe tools/palani_short.py palani-part1-short-$i > "D:/Claude Project/Ascension/palani-part1-short-$i/work/render90.log" 2>&1 && break
    echo "short $i try $try failed"; sleep 120
  done
  date; echo done $i
done
echo ALLDONE
