#!/bin/sh
# Task 2 batch (8 processes per level, levels sequential)
for r in F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 F13; do python adv_run.py full $r 7 8; done
for m in 9 10 11 12; do python adv_run.py sample $m 8; done
