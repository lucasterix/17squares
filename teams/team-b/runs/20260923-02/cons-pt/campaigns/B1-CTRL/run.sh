#!/bin/sh
# run from the cons-pt directory; one process per spec
node pt_runner_v4.js --spec campaigns/B1-CTRL/spec_p1.json --out campaigns/B1-CTRL/p1 > campaigns/B1-CTRL/p1.log 2>&1 &
node pt_runner_v4.js --spec campaigns/B1-CTRL/spec_p2.json --out campaigns/B1-CTRL/p2 > campaigns/B1-CTRL/p2.log 2>&1 &
node pt_runner_v4.js --spec campaigns/B1-CTRL/spec_p3.json --out campaigns/B1-CTRL/p3 > campaigns/B1-CTRL/p3.log 2>&1 &
wait
