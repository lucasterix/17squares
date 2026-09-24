#!/bin/sh
# run from the cons-pt directory; one process per spec
node pt_runner_v4.js --spec campaigns/B2-REJ08/spec_p1.json --out campaigns/B2-REJ08/p1 > campaigns/B2-REJ08/p1.log 2>&1 &
node pt_runner_v4.js --spec campaigns/B2-REJ08/spec_p2.json --out campaigns/B2-REJ08/p2 > campaigns/B2-REJ08/p2.log 2>&1 &
node pt_runner_v4.js --spec campaigns/B2-REJ08/spec_p3.json --out campaigns/B2-REJ08/p3 > campaigns/B2-REJ08/p3.log 2>&1 &
wait
