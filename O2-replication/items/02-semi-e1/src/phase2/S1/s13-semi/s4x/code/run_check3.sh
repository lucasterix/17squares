#!/bin/bash
# p2-s13-semi: third checker (JavaScript) on the STRUT-4 certificates D03 (s12a, read-only input) and D034 (s4x),
# then the tampered D034 controls (expected exit 1).
cd "$(dirname "$0")"
NODE=/opt/homebrew/bin/node
EX=../logs/exit_codes_check3.txt
: > $EX
echo "check3 start $(date)"
/usr/bin/time -p $NODE check3.mjs ../cert/cert_D034.npz D034 > ../logs/check3_D034.log 2>&1; echo "check3 D034 exit $? (expected 0)" >> $EX
/usr/bin/time -p $NODE check3.mjs /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4/cert/cert_D03.npz D03 > ../logs/check3_D03.log 2>&1; echo "check3 D03 exit $? (expected 0)" >> $EX
for T in XTA XTB XTC; do
  /usr/bin/time -p $NODE check3.mjs ../cert/tamper_$T.npz D034 > ../logs/check3_neg_$T.log 2>&1; echo "check3 $T exit $? (expected 1)" >> $EX
done
/usr/bin/time -p $NODE check3.mjs ../cert/tamper_XTE.npz D034u20 > ../logs/check3_neg_XTE.log 2>&1; echo "check3 XTE_as_D034u20 exit $? (expected 1)" >> $EX
/usr/bin/time -p $NODE check3.mjs ../cert/cert_D034.npz D035 > ../logs/check3_neg_D034_as_D035.log 2>&1; echo "check3 D034_as_D035 exit $? (expected 1)" >> $EX
echo "check3 done $(date)"
