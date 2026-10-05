"""g1_hook.py -- g1-burns-pilot: optional tied-leaf hook for tbnb.evaluate (G1_LEAF=1), Route T with leaves.
Gate (cheap): every class with n = 1 has position width <= G1_GATE_POS; then the leaf producer leaf_cli.py runs as a
subprocess in the flint venv (tied image enumeration + n2 nogoods; survivors closed by SEMI-Burns or SEMI-first g10
piece trees, stop at the first failing survivor; limits G1L_*).  The result record carries the certificate path and
SHA-256; the certificate is checked post hoc by check_tsb.py (never trusted from the producer)."""
import os, sys, json, subprocess, hashlib
from fractions import Fraction as F
GDIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PY1 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'


def gate(classes):
    mp = float(os.environ.get('G1_GATE_POS', '0.15'))
    for c in classes:
        if int(c['n']) == 1:
            x0, x1, y0, y1 = (F(str(v)) for v in c['box'])
            if max(x1 - x0, y1 - y0) > mp:
                return False
    return True


def evaluate_hook(rundir, node, fname):
    logf = os.path.join(rundir, 'g1leaf.jsonl')
    if not gate(node['classes']):
        return None
    ext = os.path.join(rundir, 'cert', 'ext'); os.makedirs(ext, exist_ok=True)
    tag = fname(node['id'])
    nf = os.path.join(ext, 'g1_%s.node.json' % tag); cf = os.path.join(ext, 'g1_%s.json' % tag)
    open(nf, 'w').write(json.dumps({'classes': node['classes']}))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    try:
        p = subprocess.run([PY1, os.path.join(GDIR, 'code', 'leaf_cli.py'), nf, cf, node['id'], os.path.join(ext, 'g1_%s.d' % tag)],
                           capture_output=True, text=True, timeout=float(os.environ.get('G1L_TIMEOUT', '400')), env=env)
        r = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception as e:
        r = dict(ok=False, reason='hook: ' + repr(e)[:120])
    open(logf, 'a').write(json.dumps(dict(id=node['id'], **{k: r.get(k) for k in ('ok', 'reason', 'nsurv', 'done', 'cpu', 'members_out_of_chart', 'members_in_chart')})) + '\n')
    if not r.get('ok'):
        return None
    return dict(status='excluded_semiburns_tied', cert=os.path.relpath(cf, rundir), cert_sha256=r['cert_sha256'],
                binding_sha256=r['binding_sha256'], tsb_nsurv=r.get('nsurv'), leaf_cpu=r.get('cpu'))
