#!/bin/bash
python3 -u cover_driver4.py 3 12 2 > log_cover4_f12.txt 2>&1
export EXCLUDE_PATTERNS='[[["BL","BR","TL","TR"],[1,2,2,2]]]'
python3 -u cover_driver4.py 3 11,10,9,8,7,6,5 4 0 > log_cover4_f11down.txt 2>&1
