#!/bin/sh
# run from the cons-pt directory; one process per spec
node pt_runner_v1.js --spec campaigns/CAL1/spec_p1.json --out campaigns/CAL1/p1 > campaigns/CAL1/p1.log 2>&1 &
node pt_runner_v1.js --spec campaigns/CAL1/spec_p2.json --out campaigns/CAL1/p2 > campaigns/CAL1/p2.log 2>&1 &
node pt_runner_v1.js --spec campaigns/CAL1/spec_p3.json --out campaigns/CAL1/p3 > campaigns/CAL1/p3.log 2>&1 &
wait
