#!/bin/bash
# Wartet, bis der Baum in FTDIR exakt PASS ist, und übernimmt ihn dann mit tools/ft_merge.sh (F/schranke, 04.10.2026).
# usage: tools/ft_autmerge.sh FTDIR FAM RID
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
cd $M && source env.sh
until [ "$($PY -c "import json; print(json.load(open('$M/$1/certs/tree_$2_$3_cert.json'))['status'])" 2>/dev/null)" = "PASS" ]; do sleep 120; done
$M/tools/ft_merge.sh $1 $2 $3 >> $M/tmp/rr_lib/autocert.log 2>&1
