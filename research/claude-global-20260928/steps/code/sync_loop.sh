#!/bin/bash
# every 20 min: export the cloud tbnb families (root, events, lib) to steps/js_offload/ and push,
# so another machine can resume exactly there (tbnb.py continues from events.jsonl)
cd /tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/charge
R=/home/user/17squares; P=research/claude-global-20260928/steps/js_offload
while true; do
  ./js_offload_export.sh >> log_sync.txt 2>&1
  git -C $R add $P >> log_sync.txt 2>&1
  git -C $R commit -qm "js_offload: Zwischenstand der Cloud-Familien (Fortsetzungspunkt)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01DjnR5tDtoTKh2LWrM6eBEH" -- $P >> log_sync.txt 2>&1
  for i in 1 2 3 4; do git -C $R push -q origin claude/epic-wozniak-59y8ab >> log_sync.txt 2>&1 && break; sleep $((2**i)); done
  sleep 1200
done
