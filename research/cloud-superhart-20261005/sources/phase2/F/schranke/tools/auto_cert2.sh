#!/bin/bash
# s17: alle 5 min ausschließende Zustände ohne Zertifikat exakt prüfen (cert_batch), bis zu NPAR parallel;
# Sperre je Zustand: Verzeichnis certs/<b>.lock (mkdir atomar).  CERT_ONLY (Regex auf den Zustandsnamen) beschränkt die
# Prüfung auf die eigenen Wurzelfälle eines Rechners (Mac: gespiegelte Server-Zustände nicht doppelt prüfen).  Stopp: STOP_AUTOCERT2.
source "${ENVSH:?ENVSH fehlt}"; cd "$S" || exit 1
NPAR=${NPAR:-3}
while true; do
  list=$($PY - <<'PYEOF'
import pickle, glob, os, re
out = []
for p in sorted(glob.glob('state/*_PR*.pkl') + glob.glob('state/*_I0.pkl') + glob.glob('state/*_s0.pkl') + glob.glob('state/*_N0.pkl')):
    b = os.path.basename(p)[:-4]
    if os.environ.get('CERT_ONLY') and not re.match(os.environ['CERT_ONLY'], b):
        continue
    if os.path.exists('certs/%s_verify.json' % b) or os.path.isdir('certs/%s.lock' % b):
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
  for st in $list; do
    b=$(basename "$st" .pkl)
    while (( $(jobs -rp | wc -l) >= NPAR )); do sleep 10; done
    mkdir "certs/$b.lock" 2>/dev/null || continue
    echo "== $(date '+%H:%M:%S') $st" >> logs/auto_cert2.log
    ( tools/cert_batch.sh "$st" >> logs/auto_cert2.log 2>&1 ) &
  done
  [[ -f STOP_AUTOCERT2 ]] && { wait; break; }
  sleep 300
done
