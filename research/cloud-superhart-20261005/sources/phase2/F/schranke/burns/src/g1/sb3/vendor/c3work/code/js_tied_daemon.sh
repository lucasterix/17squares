#!/bin/bash
# JS replay for every tied certificate with a Python PASS and no JS output yet (sequential, low priority)
while true; do
  for v in iv_*_verify.json; do
    s=${v%_verify.json}
    if [ ! -f ${s}_js_out.json ] && [ ! -f .jstied_$s ] && grep -q '"status": "PASS"' $v; then
      touch .jstied_$s
      nice -n 10 ./js_tied_check.sh $s >> log_jstied_daemon.txt 2>&1
    fi
  done
  sleep 120
done
