#!/bin/sh
# point certificates at the exact witness tilts (8 instances) for two strengthening variants
cd c14x
M1a=8490713/25600000,1828193/5120000
M2a=2163319/6400000,2163319/6400000
for H in 0101 0202; do
 for sg in "1,1 $M1a pp" "-1,-1 $M1a mm" "1,-1 $M2a pm" "-1,1 $M2a mp"; do
  set -- $sg
  for var in wl aa; do
   if [ $var = wl ]; then ST=wl; PR=; else ST=aa; PR=12:21; fi
   out=../certs_point/pt_${H}_${3}_${var}.json
   [ -f $out ] && continue
   echo "== $H $3 $var"
   C14X_STRONG=$ST C14X_AA_PAIRS=$PR perl -e 'alarm shift; exec @ARGV' 1200 /opt/homebrew/bin/python3 probe2.py 20 $H,$H $1 $2 $2 60000 1/16 $out
  done
 done
done
