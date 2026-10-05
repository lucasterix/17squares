#!/bin/bash
# Exakte Prüfung ausschließender Zustände (F/schranke): Export -> Python (verify_classprofile_rules) -> JS (verify_box,
# unverändert) -> Abgleich.  usage: ENVSH=... tools/cert_batch.sh STATE.pkl [STATE.pkl ...]
source "${ENVSH:?ENVSH fehlt}"; cd "$S" || exit 1
mkdir -p certs
for st in "$@"; do
  b=$(basename "$st" .pkl); c=certs/${b}_cert.json
  if [[ ! -f certs/${b}_verify.json ]]; then
    nice -n 5 $PY tools/export_rules.py "$st" "$c" > logs/export_${b}.log 2>&1 || { echo "$b EXPORT-FEHLER $(tail -1 logs/export_${b}.log)"; continue; }
    nice -n 5 $PY tools/verify_classprofile_rules.py "$c" $KLEDDAMAG_SRC/../certificate.json > certs/${b}_verify.json 2> logs/verify_${b}.err
    $PY -c "import json; c=json.load(open('$c')); c['normalized_target']=c['target']; json.dump(c,open('certs/${b}_cert_js.json','w'))"
    nice -n 5 node code/verify_box.js certs/${b}_cert_js.json certs/${b}_js_out.json > logs/js_${b}.log 2>&1
    # ohne Zusatz-Regeln: zusätzlich der UNVERÄNDERTE Produktionsprüfer (code/verify_classprofile.py)
    if [[ "$($PY -c "import json; print(json.load(open('$c')).get('extra_threshold_orbits', 0))")" == 0 ]]; then
      nice -n 5 $PY code/verify_classprofile.py "$c" $KLEDDAMAG_SRC/../certificate.json > certs/${b}_verify_orig.json 2> logs/verify_orig_${b}.err
    fi
  fi
  $PY - "$b" <<'EOF'
import json, sys, hashlib
b = sys.argv[1]
try:
    v = json.load(open('certs/%s_verify.json' % b))
except Exception as e:
    print(b, 'PY-FEHLER', repr(e)[:120]); sys.exit()
try:
    j = json.load(open('certs/%s_js_out.json' % b))
    hin = hashlib.sha256(open('certs/%s_cert_js.json' % b, 'rb').read()).hexdigest()
    jm = (j['status'] == v['status'] and int(j['surplus']) == v['surplus'] and [int(x) for x in j['class_minima']] == [c['gamma'] for c in v['classes']]
          and j.get('certificate_sha256') == hin)
    js = j['status']
except Exception as e:
    jm = False; js = 'JS-FEHLER ' + repr(e)[:80]
print('%-34s PY %s Überschuss %d | JS %s | js_match %s | Profil %s | %d s' % (b, v['status'], v['surplus'], js, jm, v['profile'], round(v['seconds'])))
EOF
done
