#!/bin/bash
# hourly: exact verification of all tbnb leaves (JS replay offloaded to the server: JS_RUN=0),
# import of server JS outputs, export + push of the family data for the server
export KLEDDAMAG_SRC=/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/kleddamag/bounds/4.66001/global_src
export JS_SAMPLE=0.25 JS_RUN=0
cd /tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/charge
R=/home/user/17squares
while true; do
  ./js_offload_import.sh >> log_js_offload.txt 2>&1
  for d in tbnb_3333 tbnb_f*_c*; do
    [ -f $d/events.jsonl ] || continue
    s=0.25; [ $d = tbnb_3333 ] && s=1
    JS_SAMPLE=$s nice -n 8 python3 -u tbnb_certify.py $d --partial --verify --js >> log_cert_$d.txt 2>&1
  done
  ./js_offload_export.sh >> log_js_offload.txt 2>&1
  git -C $R add research/claude-global-20260928/steps/js_offload >> log_js_offload.txt 2>&1
  git -C $R commit -qm "js_offload: Familienstand für die Server-JS-Nachrechnung aktualisiert

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01DjnR5tDtoTKh2LWrM6eBEH" -- research/claude-global-20260928/steps/js_offload >> log_js_offload.txt 2>&1 \
    && git -C $R push -q origin claude/epic-wozniak-59y8ab >> log_js_offload.txt 2>&1
  sleep 3600
done
