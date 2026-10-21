#!/bin/sh
set -e
PY=/opt/homebrew/bin/python3
O20_CACHE=out/verify_cache_B.json $PY verify_jobs.py out/verify_derivedB.json certs_derived/H1H1_pp_ta__DH certs_derived/H1H1_pm_ta__DS certs_derived/H1H1_pm_ta__H certs_derived/H1H1_pm_ta__HDS certs_derived/H1H1_pm_tb__H certs_derived/H1H1_pm_tb__HDS certs_derived/H1H1_pp__D certs_derived/H1H1_pp__H certs_derived/H1H1_pp__DH certs_derived/H1H1_pm__DS certs_derived/H1H1_pm__H certs_derived/H1H1_pm__HDS $(ls certs_derived/S_*.jsonl.gz | sed 's/.jsonl.gz//')
echo FINAL_B_DONE
