#!/bin/bash
# s17: alle 10 min ausschließende Zustände ohne Zertifikat exakt prüfen (cert_batch).  Stopp: Datei STOP_AUTOCERT.
source "${ENVSH:?ENVSH fehlt}"; cd "$S" || exit 1
while true; do
  list=$($PY - <<'PYEOF'
import pickle, glob, os
out = []
for p in sorted(glob.glob('state/*_PR*.pkl') + glob.glob('state/*_I0.pkl')):
    b = os.path.basename(p)[:-4]
    if os.path.exists('certs/%s_verify.json' % b):
        continue
    try:
        st = pickle.load(open(p, 'rb'))
    except Exception:
        continue
    h = st.get('hist') or []
    if h and h[-1].get('status') == 'excluded':
        out.append(p)
print(' '.join(out))
PYEOF
)
  if [[ -n "$list" ]]; then echo "== $(date '+%H:%M:%S') $list" >> logs/auto_cert.log; tools/cert_batch.sh $list >> logs/auto_cert.log 2>&1; fi
  [[ -f STOP_AUTOCERT ]] && break
  sleep 600
done
