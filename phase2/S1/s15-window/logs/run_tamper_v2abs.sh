cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window/exact
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
for T in T1_flip_a_code T2_drop_W_cell T3_halve_S T7_no_W_cells T9_flip_d_code P1_refine_K1_to_K2; do
  $PY check_window.py ../runs/nc_tamper/$T.json --theta 0.45 0.65 --control --v2abs --maxdepth 32 > ../logs/tamper_v2abs_$T.log 2>&1
  echo "$T exit $? $(tail -1 ../logs/tamper_v2abs_$T.log)"
done
