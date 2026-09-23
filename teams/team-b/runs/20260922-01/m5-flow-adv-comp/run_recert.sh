#!/bin/sh
# full independent re-certification, 2 processes per level
N=${1:-2}
python adv_run.py full F1 9 $N
for r in F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 F13; do python adv_run.py full $r 8 $N; done
for r in F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 F13; do python adv_run.py full $r 6 $N; done
python adv_run.py full F1 10 $N
for r in F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 F13; do python adv_run.py full $r 9 $N; done
