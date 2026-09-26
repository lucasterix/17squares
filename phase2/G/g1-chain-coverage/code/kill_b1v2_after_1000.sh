#!/bin/zsh
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage
until grep -q "^1000 " $D/logs/b1v2_sample.log 2>/dev/null; do sleep 3; done
pkill -f "b1v2_sample.py 4000"
echo "b1v2 stopped after 1000 records $(date)"
