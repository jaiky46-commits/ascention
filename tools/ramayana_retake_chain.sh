#!/bin/bash
# waits until the Shorts voice job AND the shorts chain are finished, then generates retakes (never two heavy jobs at once)
CH="/d/Claude Project/Ascension/ramayana-south-part1/shorts/chain_done.txt"
until [ -f "$CH" ]; do sleep 60; done
cd "/d/Claude Project/VoiceTest"
"/d/Claude Project/VoiceTest/voice/venv/Scripts/python.exe" gen_ramayana_retakes.py > "/d/Claude Project/VoiceTest/ramayana_retakes.log" 2>&1
