#!/bin/bash
export KEEP=keep_orbits_v1.pkl KLEDDAMAG_SRC=
export KLEDDAMAG_SRC=/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/kleddamag/bounds/4.66001/global_src
while kill -0 7254 2>/dev/null; do sleep 20; done
export EXCLUDE_PATTERNS='[[["BL","BR","TL","TR"],[1,2,2,2]]]'
python3 -u cover_driver3.py 4 11,10,9,8,7,6,5 4 0 > log_cover3_f11down.txt 2>&1
