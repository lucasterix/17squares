"""tg10_ext.py -- certifier-side glue for the TIED g10 leaf 'excluded_g10' in tbnb_certify.py (d1-tied-g10).

A leaf of a tied tbnb run is 'excluded_g10' if its result record (events.jsonl) or, post hoc, the last line for its
id in RUNDIR/cert/ext/index.jsonl (only for leaves logged as 'residual') carries
    status='excluded_g10', cert='cert/ext/tg10_<fname(id)>.json', binding_sha256, cert_sha256.
Verification (never trusts the record):
  * the certificate file must lie in RUNDIR/cert/ext and have the recorded SHA-256;
  * binding: sha256 of the canonical class list of the REPLAYED node (tree replay of tbnb_certify.py) must equal
    the record's and the certificate's binding_sha256, and the certificate's class list must equal the replayed
    node verbatim (node ids are reused after pruning: binding by content, never by id);
  * the independent checker check_tg10.py CERT NODE must exit 0 (it re-derives the D4 images, checks every nogood
    proof with n2 check_proof.py, re-runs the coverage search, and runs g10_contain_exact.py and check_chain.py on
    every survivor piece).
Environment: TG10_HOME (directory containing check_tg10.py; default: this file's directory), TG10_CHECK_PY (python
with python-flint >= 0.9, mpmath, highspy not needed), TG10_TIMEOUT (s, default 3600 per leaf)."""
import os, sys, json, hashlib, subprocess

HOME = os.environ.get('TG10_HOME') or os.path.dirname(os.path.abspath(__file__))
CHECKER = os.path.join(HOME, 'check_tg10.py')
PY = os.environ.get('TG10_CHECK_PY') or sys.executable
STATUS = 'excluded_g10'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(classes):
    from fractions import Fraction as F
    return [dict(name=str(c.get('name', 'c')), n=int(c['n']), box=[str(F(str(v))) for v in c['box']],
                 k0=int(c['k0']), k1=int(c['k1'])) for c in classes]


def binding_sha256(classes):
    return sha(json.dumps(canon(classes), sort_keys=True, separators=(',', ':')).encode())


def index(rundir):
    """post-hoc upgrades of residual leaves: id -> last record"""
    out = {}
    p = os.path.join(rundir, 'cert', 'ext', 'index.jsonl')
    if os.path.exists(p):
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get('status') == STATUS and 'id' in r:
                out[r['id']] = r
    return out


def record_for(rundir, nid, res, idx):
    if res.get('status') == STATUS:
        return res
    if res.get('status') == 'residual' and nid in idx:
        return idx[nid]
    return None


def verify_leaf(rundir, nid, classes, rec):
    """returns dict(ok, reason, checker verdict)"""
    ent = dict(id=nid, cert=rec.get('cert'), ok=False)
    try:
        base = os.path.realpath(os.path.join(rundir, 'cert', 'ext'))
        path = os.path.realpath(os.path.join(rundir, rec['cert']))
        if not path.startswith(base + os.sep):
            raise ValueError('certificate outside RUNDIR/cert/ext')
        raw = open(path, 'rb').read()
        ent['cert_sha256'] = sha(raw)
        if rec.get('cert_sha256') != ent['cert_sha256']:
            raise ValueError('cert_sha256 of the record != file')
        b = binding_sha256(classes)
        ent['binding_sha256'] = b
        if rec.get('binding_sha256') != b:
            raise ValueError('record binding_sha256 != binding of the replayed node')
        d = json.loads(raw)
        if d.get('binding_sha256') != b or d.get('classes') != canon(classes):
            raise ValueError('certificate is not bound to the replayed node')
        od = os.path.join(base, 'out'); os.makedirs(od, exist_ok=True)
        nf = os.path.join(od, 'node_%s.json' % ent['cert_sha256'][:16])
        open(nf, 'w').write(json.dumps({'classes': classes}, indent=1, sort_keys=True, default=str) + '\n')
        p = subprocess.run([PY, CHECKER, path, nf], capture_output=True, text=True,
                           timeout=int(os.environ.get('TG10_TIMEOUT', '3600')))
        v = None
        for line in reversed(p.stdout.strip().splitlines()):
            if line.startswith('{'):
                v = json.loads(line); break
        ent['checker_exit'] = p.returncode
        ent['checker'] = v
        if p.returncode != 0 or not v or v.get('status') != 'PASS' or v.get('cert_sha256') != ent['cert_sha256']:
            raise ValueError('check_tg10 FAIL (exit %d): %s' % (p.returncode, (v or {}).get('error')))
        ent['ok'] = True
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as e:
        ent['reason'] = str(e)[:300]
    return ent


# ------------------------------------------------------------------------------------------------ tbnb hook (optional)
def _legal_width(c):
    """legal centre extent (box cut with [r0, T - r0]) and angle window in degrees (float, gating only)"""
    import math
    from fractions import Fraction as F
    T = 4675530093604551 / 10 ** 15; THI = 20711 / 50000
    x0, x1, y0, y1 = (float(F(str(v))) for v in c['box'])
    ta = 2 * math.atan(min(int(c['k0']) / 6000, THI)); tb = 2 * math.atan(min(int(c['k1']) / 6000, THI))
    r0 = 0.5 if int(c['k0']) == 0 else 0.5 * (math.cos(ta) + math.sin(ta))
    w = max(min(x1, T - r0) - max(x0, r0), min(y1, T - r0) - max(y0, r0))
    deg = math.degrees(2 * tb) if int(c['k0']) == 0 else math.degrees(tb - ta)
    return w, deg


def gate(classes, maxpos=None, maxdeg=None, maxfree=None):
    """None if the node is not small enough, else the list of 'free' class indices (enumerated, left out of chains)"""
    ev = os.environ.get
    maxpos = float(ev('TG10_MAXPOS', '0.125')) if maxpos is None else maxpos
    maxdeg = float(ev('TG10_MAXDEG', '4.2')) if maxdeg is None else maxdeg
    maxfree = int(ev('TG10_MAXFREE', '1')) if maxfree is None else maxfree
    free = []
    for i, c in enumerate(classes):
        if int(c['n']) < 1:
            continue
        w, deg = _legal_width(c)
        if w > maxpos or deg > maxdeg:
            free.append(i)
    return free if len(free) <= maxfree else None


def evaluate_hook(rundir, node, fname=None):
    """tbnb.evaluate hook: gate -> producer (subprocess, TG10_PY) -> optional check (TG10_HOOK_VERIFY=1, default) ->
    result fields (status excluded_g10, cert, binding_sha256, cert_sha256) or None."""
    free = gate(node['classes'])
    if free is None:
        return None
    fn = fname or (lambda s: s)
    ext = os.path.join(rundir, 'cert', 'ext'); os.makedirs(ext, exist_ok=True)
    tag = fn(node['id'])
    nf = os.path.join(ext, 'out', 'hook_%s.node.json' % tag); os.makedirs(os.path.dirname(nf), exist_ok=True)
    open(nf, 'w').write(json.dumps({'classes': node['classes']}, default=str))
    py = os.environ.get('TG10_PY') or PY
    try:
        p = subprocess.run([py, os.path.join(HOME, 'tg10_cli.py'), nf, ext, tag, '--skip', ','.join(str(i) for i in free),
                            '--max_surv', os.environ.get('TG10_MAX_SURV', '2000')], capture_output=True, text=True,
                           timeout=int(os.environ.get('TG10_TIMEOUT', '3600')))
    except subprocess.TimeoutExpired:
        return None
    try:
        r = json.loads(p.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return None
    if p.returncode != 0 or not r.get('ok'):
        return None
    rec = dict(status=STATUS, cert=os.path.relpath(r['cert'], rundir), binding_sha256=r['binding_sha256'],
               cert_sha256=r['cert_sha256'], tg10_nsurv=r.get('nsurv'), tg10_cpu=r.get('cpu'), tg10_free=free)
    if os.environ.get('TG10_HOOK_VERIFY', '1') == '1':
        v = verify_leaf(rundir, node['id'], node['classes'], rec)
        if not v['ok']:
            return None
    return rec
