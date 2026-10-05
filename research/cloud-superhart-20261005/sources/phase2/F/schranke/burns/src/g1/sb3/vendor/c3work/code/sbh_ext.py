"""sbh_ext.py -- sb3-handover: leaf status 'excluded_semiburns' for the UNTIED class B&B bnb2.py (step 2c), certified in
bnb_certify.py through c3-adapter's leaf_ext.py (patch deliver/leaf_ext_semiburns.patch adds the status there).

Leaf certificate RUNDIR/cert/ext/sb_<fname(id)>.json (deterministic JSON):
  {"format": "sb3-semiburns-untied/1", "node_id", "classes" (canonical, verbatim from the node), "binding_sha256",
   "nsq": 17, "L_min", "T", "pieces": [{"L": [La, Lb], "tau", "layer", "g", "pi": {label: class index}}]}
Record (events.jsonl result, or post-hoc RUNDIR/cert/ext/index.jsonl line for a 'residual' leaf):
  {"id", "status": "excluded_semiburns", "cert": "cert/ext/sb_<fname>.json", "binding_sha256", "cert_sha256"}.
Verification (never trusts the record): the file lies in RUNDIR/cert/ext and has the recorded SHA-256; the binding
hash of the REPLAYED node's classes equals the record's and the file's; the file's classes equal the replayed node's
canonical classes; the node is untied with 17 classes (n = 1), x0, y0 >= 0; path A (sbh_core.verify_witness, in
process) and path B (sbh_check.py, separate process) both accept the witness.
Claim of an accepted leaf: no packing with L in [L_min, T] realises the node (SEMI-Burns, sb2-cert Theorem 2, with the
centred-placement transfer); L < L_min = 466001/100000 by Kleddamag (EXTERN).
Environment: SB3_HOME (directory containing sbh_core.py / sbh_check.py and ../data; default: this file's directory),
SB3_CHECK_PY (python with python-flint >= 0.9 and mpmath), SB3_TIMEOUT (s, default 600)."""
import os, sys, json, hashlib, subprocess

HOME = os.environ.get('SB3_HOME') or os.path.dirname(os.path.abspath(__file__))
PY = os.environ.get('SB3_CHECK_PY') or sys.executable
STATUS = 'excluded_semiburns'
FMT = 'sb3-semiburns-untied/1'


class Refused(Exception):
    pass


def fname(nid, limit=120):
    if len(nid) <= limit:
        return nid
    return nid[:40] + '~' + hashlib.sha256(nid.encode()).hexdigest()[:32]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def dumps(obj):
    return json.dumps(obj, indent=1, sort_keys=True) + '\n'


def rel(nid):
    return 'cert/ext/sb_%s.json' % fname(nid)


def _inside(rundir, relp):
    base = os.path.realpath(os.path.join(rundir, 'cert', 'ext'))
    p = os.path.realpath(os.path.join(rundir, relp))
    if not p.startswith(base + os.sep):
        raise Refused('certificate path outside RUNDIR/cert/ext')
    return p


LMIN_S, T_S = '466001/100000', '4675530093604551/1000000000000000'


def canon_untied(classes):
    """identical to sbh_core.canon_untied (pure Python: this module runs in the certifier's python without flint)"""
    from fractions import Fraction as Q
    return [dict(name=str(c.get('name', 'c')), n=int(c.get('n', 1)), box=[str(Q(str(v))) for v in c['box']],
                 k0=int(c['k0']), k1=int(c['k1']), signs=sorted(int(v) for v in c['signs'])) for c in classes]


def binding_sha256(classes):
    return sha(json.dumps(canon_untied(classes), sort_keys=True, separators=(',', ':')).encode())


def export(nid, classes, pieces):
    return dumps(dict(format=FMT, node_id=nid, classes=canon_untied(classes), binding_sha256=binding_sha256(classes),
                      nsq=len(classes), L_min=LMIN_S, T=T_S, pieces=pieces))


def _run(args):
    try:
        pr = subprocess.run([PY] + args, capture_output=True, text=True, timeout=int(os.environ.get('SB3_TIMEOUT', '600')))
        return pr.returncode, pr.stdout
    except subprocess.TimeoutExpired:
        return -9, ''


def _outdir(rundir):
    d = os.path.join(rundir, 'cert', 'ext', 'out'); os.makedirs(d, exist_ok=True); return d


def assert_untied17(classes):
    from fractions import Fraction as Q
    if len(classes) != 17:
        raise Refused('node must have 17 classes')
    for c in classes:
        if int(c['n']) != 1:
            raise Refused('untied node: every class n = 1')
        b = [Q(str(v)) for v in c['box']]
        if b[0] < 0 or b[2] < 0:
            raise Refused('x0, y0 >= 0 required')


def produce(rundir, nid, classes):
    """search a witness for the (replayed) node with path A (subprocess); writes the certificate, returns the record
    or None"""
    try:
        assert_untied17(classes)
    except Refused:
        return None
    od = _outdir(rundir); h = binding_sha256(classes)[:24]
    nf = os.path.join(od, 'sbnode_%s.json' % h); wf = os.path.join(od, 'sbwit_%s.json' % h)
    open(nf, 'w').write(json.dumps(dict(classes=classes)))
    rc, so = _run([os.path.join(HOME, 'sbh_core.py'), nf, wf])
    if rc != 0 or not os.path.exists(wf):
        return None
    w = json.load(open(wf))
    txt = export(nid, classes, w['pieces'])
    p = os.path.join(rundir, rel(nid)); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w').write(txt)
    return dict(id=nid, status=STATUS, cert=rel(nid), binding_sha256=binding_sha256(classes), cert_sha256=sha(txt.encode()))


def verify(rundir, nid, classes, rec):
    """exact verification of one excluded_semiburns leaf; returns dict(ok, reason)"""
    ent = dict(id=nid, kind=STATUS, cert=rec.get('cert') if rec else None, ok=False)
    try:
        assert_untied17(classes)
        p = _inside(rundir, rec['cert'])
        raw = open(p, 'rb').read()
        if sha(raw) != rec.get('cert_sha256'):
            raise Refused('cert_sha256')
        d = json.loads(raw)
        b = binding_sha256(classes)
        if not (rec.get('binding_sha256') == b == d.get('binding_sha256')):
            raise Refused('binding (content of the replayed node)')
        if d.get('classes') != canon_untied(classes) or d.get('format') != FMT:
            raise Refused('certificate classes/format differ from the replayed node')
        if export(d['node_id'], classes, d['pieces']).encode() != raw:
            raise Refused('re-export differs')
        nf = os.path.join(_outdir(rundir), 'replayed_%s.json' % b[:24])
        open(nf, 'w').write(json.dumps(dict(classes=classes)))
        rc, so = _run([os.path.join(HOME, 'sbh_core.py'), '--verify', p, nf])
        if rc != 0 or '"PASS"' not in so:
            raise Refused('path A rejects: %s' % so.strip()[-160:])
        rc, so = _run([os.path.join(HOME, 'sbh_check.py'), p, nf])
        if rc != 0 or '"PASS"' not in so:
            raise Refused('path B rejects: %s' % so.strip()[-160:])
        ent['ok'] = True
    except (Refused, OSError, ValueError, KeyError, TypeError) as e:
        ent['reason'] = str(e)[:200]
    return ent


if __name__ == '__main__':
    # self-test: python3 sbh_ext.py NODE.json WORKDIR  -> produce + verify (+ one tampered record)
    node = json.load(open(sys.argv[1])); cls = node['classes'] if isinstance(node, dict) else node
    wd = sys.argv[2]; os.makedirs(os.path.join(wd, 'cert', 'ext'), exist_ok=True)
    rec = produce(wd, 'selftest', cls)
    if rec is None:
        print(json.dumps(dict(produce='FAIL'))); sys.exit(1)
    e1 = verify(wd, 'selftest', cls, rec)
    bad = dict(rec, binding_sha256='0' * 64); e2 = verify(wd, 'selftest', cls, bad)
    print(json.dumps(dict(positive=e1, negative_binding=e2)))
    sys.exit(0 if e1['ok'] and not e2['ok'] else 1)
