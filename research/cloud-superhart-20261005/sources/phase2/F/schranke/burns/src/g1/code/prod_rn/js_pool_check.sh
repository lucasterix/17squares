#!/bin/bash
# JS replay of the 9 standard class minima of an untied certificate; compare with the Python pool.
c=$1; b=${c%_ucert.json}
python3 to_js_untied.py $c js_pool_$b.json pool > /dev/null
node verify_untied.js js_pool_$b.json js_pool_${b}_out.json > /dev/null
python3 - << PY
import json
js=json.load(open('js_pool_${b}_out.json')); py=json.load(open('${b}_ucert_pool.json'))
names=['interior','corner_BL','corner_BR','corner_TR','corner_TL','side_B','side_R','side_T','side_L']
ok=all(int(js['class_minima'][i])==py['gamma'][n] for i,n in enumerate(names)) and int(js['budget_units'])==py['budget_units']
print('JSPOOL', '$b', 'MATCH' if ok else 'MISMATCH', js['seconds'])
PY
