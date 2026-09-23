#!/bin/sh
cd c14x
echo "== aa12:21 only (no wl)"; C14X_STRONG=aa C14X_AA_PAIRS=12:21 perl -e 'alarm shift; exec @ARGV' 300 /opt/homebrew/bin/python3 probe2.py 20 0101,0101 1,1 8490713/25600000,1828193/5120000 8490713/25600000,1828193/5120000 30000 1/16
echo "== wl only"; C14X_STRONG=wl perl -e 'alarm shift; exec @ARGV' 300 /opt/homebrew/bin/python3 probe2.py 20 0101,0101 1,1 8490713/25600000,1828193/5120000 8490713/25600000,1828193/5120000 30000 1/16
echo "== none (original coupled)"; perl -e 'alarm shift; exec @ARGV' 300 /opt/homebrew/bin/python3 probe2.py 20 0101,0101 1,1 8490713/25600000,1828193/5120000 8490713/25600000,1828193/5120000 30000 1/16
