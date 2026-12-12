#!/bin/bash
# waits for the Part 1 Shorts voice job to finish (ALL DONE in its log), then renders shorts 1-4 one after another
cd /c/Users/Radhika/Mana_Vizhippunarvu
LOG="/d/Claude Project/VoiceTest/ramayana_female_shorts2.log"
until tr '\r' '\n' < "$LOG" | grep -q "ALL DONE"; do sleep 60; done
for n in 1 2 3 4; do
  .venv/Scripts/python tools/ramayana_short.py $n > "/d/Claude Project/Ascension/ramayana-south-part1/shorts/short$n/render.log" 2>&1
done
echo CHAIN_DONE > "/d/Claude Project/Ascension/ramayana-south-part1/shorts/chain_done.txt"
