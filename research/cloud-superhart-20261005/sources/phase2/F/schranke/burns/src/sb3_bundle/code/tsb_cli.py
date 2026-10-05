"""tsb_cli.py NODE.json CERT_OUT.json NODE_ID -- tied SEMI-Burns leaf producer CLI (for tsb_ext.evaluate_hook / post hoc).
Prints one JSON line {ok, cert, binding_sha256, cert_sha256, nsurv, cpu}; exit 0 iff a certificate was written."""
import os, sys, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tsb
nd = json.load(open(sys.argv[1])); cls = nd['classes'] if isinstance(nd, dict) else nd
ok, rec, txt = tsb.produce(sys.argv[3], cls, max_surv=int(os.environ.get('TSB_MAX_SURV', '2000')),
                           time_limit=float(os.environ.get('TSB_TIME_LIMIT', '300')))
out = dict(ok=ok, nsurv=rec.get('nsurv'), cpu=rec.get('cpu'), reason=rec.get('reason'))
if ok:
    open(sys.argv[2], 'w').write(txt)
    out.update(cert=os.path.abspath(sys.argv[2]), binding_sha256=json.loads(txt)['binding_sha256'],
               cert_sha256=hashlib.sha256(txt.encode()).hexdigest())
print(json.dumps(out)); sys.exit(0 if ok else 1)
