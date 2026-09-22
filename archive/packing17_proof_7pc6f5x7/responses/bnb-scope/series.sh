#!/bin/sh
cd /Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/bnb-scope
for spec in "2 1.9" "2 1.99" "2 1.999" "3 1.9" "3 1.99" "3 1.999" "4 1.9" "4 1.99" "4 1.999" "5 1.5" "5 1.8" "5 2.0" "5 2.1" "5 2.2" "5 2.3"; do
  set -- $spec
  ./bnb3 $1 $2 prove 100000000000 400 150 >> series.log 2>&1
done
echo DONE >> series.log
