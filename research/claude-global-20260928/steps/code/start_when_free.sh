#!/bin/bash
# usage: start_when_free.sh MAXPROC logfile cmd...
MAX=$1; LOG=$2; shift 2
while [ $(ps aux | grep -E "run_untied_cert6|exact_pool|run_classprofile2|bnb2.py|probe_" | grep -v grep | grep -v "timeout" | wc -l) -ge $MAX ]; do sleep 30; done
exec "$@" > $LOG 2>&1
