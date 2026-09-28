#!/bin/bash
# JS replay (verify_box.js, Kleddamag's BigInt kernel with box polygon) of a tied class-profile
# certificate; compares class minima, budget and surplus with the Python verifier output.
# usage: js_tied_check.sh STEM   (STEM_cert.json and STEM_verify.json must exist)
s=$1
python3 - << PY
import json
a=json.load(open('${s}_cert.json'))
a['normalized_target']=a['target']
for c in a['classes']: c['coverage']='see python certificate'
json.dump(a, open('${s}_cert_js.json','w'))
PY
node verify_box.js ${s}_cert_js.json ${s}_js_out.json > /dev/null
python3 - << PY
import json
js=json.load(open('${s}_js_out.json')); py=json.load(open('${s}_verify.json'))
ok = js['status']==py['status']=='PASS' and [int(v) for v in js['class_minima']]==[c['gamma'] for c in py['classes']] \
     and int(js['budget_units'])==py['budget_units'] and int(js['surplus'])==py['surplus']
print('JSTIED', '$s', 'MATCH' if ok else 'MISMATCH', js['status'], js['surplus'], js['seconds'])
PY
