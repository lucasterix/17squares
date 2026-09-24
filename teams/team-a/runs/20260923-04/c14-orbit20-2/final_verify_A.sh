#!/bin/sh
set -e
PY=/opt/homebrew/bin/python3
$PY verify_jobs.py out/verify_main.json certs_tile/S_0102_p certs_tile/S_010B_p certs_tile/S_010B_m certs_tile/S_0B0B_p certs_tile/H1H1_pp certs_tile/H1H1_pp_ta certs_tile/H1H1_pm certs_tile/H1H1_pm_ta certs_tile/H1H1_pm_tb
$PY verify_jobs.py out/verify_derivedA.json certs_derived/H1H1_pp_ta__D certs_derived/H1H1_pp_ta__H certs_derived/H1H1_pm_tb__DS
echo FINAL_A_DONE
