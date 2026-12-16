#!/bin/bash
# build_ep.sh <slug> <title> : uses $S/parable/<slug>/script.txt and beats.py
set -e
S=/tmp/claude-0/-home-user-ai-clipper/132bc003-409b-5da2-9270-129522500363/scratchpad; P=$S/ptt/venv/bin/python; E=$S/parable/$1
cd $S/aitrends-2d-studio
[ -f $E/vo.wav ] || $P /home/user/ai-clipper/deliverables/voice-tests/tts_kokoro.py $E/script.txt $E/vo.wav --rate 1.18 | tail -1
if [ ! -d projects/$1 ]; then $P tools/new_project.py --name $1 --voice $E/vo.wav --script $E/script.txt --aspect 9:16 --resolution 1080p --title "$2" --captions >/dev/null; $P tools/transcribe.py --project projects/$1 --script projects/$1/input/script.txt --lang en --model small | tail -1; fi
cp -r projects/parable-pole-v2/scenes/. projects/$1/scenes/
[ -f $E/cast_extra.js ] && cat $E/cast_extra.js >> projects/$1/scenes/cast.js
if [ -f $E/beats.py ]; then cat $S/parable/sb_head.py $E/beats.py $S/parable/sb_tail.py > $E/storyboard.py; python3 $E/storyboard.py projects/$1; fi
