#!/bin/sh
# serial execution of the three production batches (3 processes each), from the cons-pt directory
for c in B1-CTRL B2-REJ08 B3-REJ20; do
  date -u +%FT%TZ > campaigns/$c/started_at.txt
  sh campaigns/$c/run.sh
  date -u +%FT%TZ > campaigns/$c/finished_at.txt
done
