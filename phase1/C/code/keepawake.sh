#!/bin/bash
# Keeps the Mac from idle-sleeping while any campaign worker (camp17b/camp17c) is running; exits when all are done.
# Started 26 Sep 2026 for phase c (user: use the CPU for ~12 h). Stop early: kill this script (pid in C/logs/keepawake.pid).
while pgrep -f "worker.py --tag camp17" >/dev/null; do sleep 60; done
