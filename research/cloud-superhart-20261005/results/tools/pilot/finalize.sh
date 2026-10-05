#!/bin/bash
# Abschluss des Cloud-Laufs: frische Teilbaum-Replays, Pakete nach results/, CPU-Bilanz.  (05.10.2026)
W=/home/user/17squares/research/cloud-superhart-20261005/work; P=/home/user/17squares/research/cloud-superhart-20261005
source $W/env.sh
$PY $W/fresh/tools/fresh_subtree_certify.py ft_f10_c3r2 f10_c3 r.2 r.2.4.3
$PY $W/fresh/tools/fresh_subtree_certify.py ft_f10_c3r1 f10_c3 r.1 r.1.5
# Pakete werden überschrieben (Obermenge des Zwischenstands); MANIFEST.json listet die gültigen Dateien.
$PY $W/pilot/package_results.py ft_f10_c3r2 f10_c3 r.2 r.2.4.3 $P/results/pilot_f10_c3_r.2.4.3
$PY $W/pilot/package_results.py ft_f10_c3r1 f10_c3 r.1 r.1.5 $P/results/control_f10_c3_r.1.5
$PY $P/results/tools/cpu_ledger.py > $P/results/inventory/CPU_LEDGER.md
cat $P/results/inventory/CPU_LEDGER.md
