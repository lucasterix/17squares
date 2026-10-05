"""tsb_ext.py -- sb3-handover: certifier-side glue for the TIED SEMI-Burns leaf 'excluded_semiburns_tied' in
tbnb_certify.py (chainfix v2 + d1 patch; patch deliver/tbnb_certify_ext_semiburns.patch).  Modelled on d1's tg10_ext.py.

A leaf of a tied tbnb run is 'excluded_semiburns_tied' if its result record (events.jsonl) or, post hoc, the last line
for its id in RUNDIR/cert/ext/index.jsonl (only for leaves logged as 'residual') carries
    status='excluded_semiburns_tied', cert='cert/ext/tsb_<fname(id)>.json', binding_sha256, cert_sha256.
Verification (never trusts the record):
  * the certificate file must lie in RUNDIR/cert/ext and have the recorded SHA-256;
  * binding: sha256 of the canonical class list of the REPLAYED node must equal the record's and the certificate's
    binding_sha256, and the certificate's class list must equal the replayed node verbatim (binding by content);
  * the independent checker check_tsb.py CERT NODE must exit 0: it re-derives the D4 images, checks every nogood proof
    with n2 check_proof.py, re-runs the coverage search (full and core-first partial survivors), and verifies every
    survivor's SEMI-Burns witness with path B (sbh_check.py: exact positions, mpmath.iv angles, pinned F2 reference
    and layer specs) or its g10 pieces with g10_contain_exact.py + check_chain.py.
Claim of an accepted leaf: no packing with L_min <= L <= U_hi satisfies the node claim (SEMI-Burns, sb2-cert
Theorem 2, needs no bound on L; L_min = 466001/100000 Kleddamag EXTERN for the transfer).
Environment: TSB_HOME (directory containing check_tsb.py, sbh_check.py, ../data, ../vendor; default: this file's
directory), TSB_CHECK_PY (python with python-flint >= 0.9 and mpmath), TSB_TIMEOUT (s, default 3600 per leaf)."""
import os, sys, json, hashlib, subprocess

HOME = os.environ.get('TSB_HOME') or os.path.dirname(os.path.abspath(__file__))
CHECKER = os.path.join(HOME, 'check_tsb.py')
PY = os.environ.get('TSB_CHECK_PY') or sys.executable
STATUS = 'excluded_semiburns_tied'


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
                           timeout=int(os.environ.get('TSB_TIMEOUT', '3600')))
        v = None
        for line in reversed(p.stdout.strip().splitlines()):
            if line.startswith('{'):
                v = json.loads(line); break
        ent['checker_exit'] = p.returncode
        ent['checker'] = v
        if p.returncode != 0 or not v or v.get('status') != 'PASS' or v.get('cert_sha256') != ent['cert_sha256']:
            raise ValueError('check_tsb FAIL (exit %d): %s' % (p.returncode, (v or {}).get('error')))
        ent['ok'] = True
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as e:
        ent['reason'] = str(e)[:300]
    return ent


# ------------------------------------------------------------------------------------------------ tbnb hook (optional)
def gate(classes, maxpos=None, maxdeg=None):
    """cheap gate: every class narrow (tied SEMI needs all squares localised, sb3 ladder: +-0.01 / +-0.25 deg)"""
    import math
    from fractions import Fraction as F
    ev = os.environ.get
    maxpos = float(ev('TSB_MAXPOS', '0.04')) if maxpos is None else maxpos
    maxdeg = float(ev('TSB_MAXDEG', '1.0')) if maxdeg is None else maxdeg
    for c in classes:
        x0, x1, y0, y1 = (float(F(str(v))) for v in c['box'])
        ta = 2 * math.atan(min(int(c['k0']) / 6000, 20711 / 50000)); tb = 2 * math.atan(min(int(c['k1']) / 6000, 20711 / 50000))
        deg = math.degrees(2 * tb) if int(c['k0']) == 0 else math.degrees(tb - ta)
        if max(x1 - x0, y1 - y0) > maxpos or deg > maxdeg:
            return False
    return True


def evaluate_hook(rundir, node, fname=None):
    """tbnb.evaluate hook: gate -> producer tsb_cli.py (subprocess, TSB_PY) -> check (TSB_HOOK_VERIFY=1, default) ->
    result fields (status excluded_semiburns_tied, cert, binding_sha256, cert_sha256) or None."""
    if not gate(node['classes']):
        return None
    fn = fname or (lambda s_: s_)
    ext = os.path.join(rundir, 'cert', 'ext'); os.makedirs(os.path.join(ext, 'out'), exist_ok=True)
    tag = fn(node['id'])
    nf = os.path.join(ext, 'out', 'tsbhook_%s.node.json' % tag)
    open(nf, 'w').write(json.dumps({'classes': node['classes']}, default=str))
    py = os.environ.get('TSB_PY') or PY
    try:
        p = subprocess.run([py, os.path.join(HOME, 'tsb_cli.py'), nf, os.path.join(ext, 'tsb_%s.json' % tag), node['id']],
                           capture_output=True, text=True, timeout=int(os.environ.get('TSB_TIMEOUT', '3600')))
    except subprocess.TimeoutExpired:
        return None
    try:
        r = json.loads(p.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return None
    if p.returncode != 0 or not r.get('ok'):
        return None
    rec = dict(status=STATUS, cert=os.path.relpath(r['cert'], rundir), binding_sha256=r['binding_sha256'],
               cert_sha256=r['cert_sha256'], tsb_nsurv=r.get('nsurv'), tsb_cpu=r.get('cpu'))
    if os.environ.get('TSB_HOOK_VERIFY', '1') == '1':
        v = verify_leaf(rundir, node['id'], node['classes'], rec)
        if not v['ok']:
            return None
    return rec
