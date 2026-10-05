"""End-to-end test of the untied leaf 'excluded_semiburns' inside the PATCHED bnb_certify.py (c3 patch + leaf_ext with
deliver/leaf_ext_semiburns.patch, copies in vendor/c3work/code), run in the frame programme's python (no flint).
Mini runs (root-only bnb2 run directories) under runs/e2e_untied/<name>/:
  U1 positive: residual root upgraded post hoc (leaf_ext.py produce --kinds semiburns) -> STATUS PASS
  U2 positive: in-tree status excluded_semiburns
  N1 stale certificate (g changed, record hash updated)      -> refused, not covered
  N2 record binding changed                                   -> refused
  N3 E1 node: producer finds no witness                       -> stays residual
  N4 certificate path outside cert/ext                        -> refused
  N5 witness moved to a node with square 3 shifted by 0.2 (re-bound, re-hashed) -> refused (paths A/B)
usage: test_e2e_untied.py   (exit 0 iff all expectations hold)"""
import os, sys, json, shutil, subprocess, hashlib, copy
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
sys.argv = sys.argv[:1] + ['x']
import test_untied as tu
from fractions import Fraction as Q

PYF = '/Users/lucas/s17/17squares/research/claude-global-20260928/steps/local/.venv/bin/python3'
PYV = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
CODE = os.path.join(ROOT, 'vendor', 'c3work', 'code')
RUNS = os.path.join(ROOT, 'runs', 'e2e_untied')
ENV = dict(os.environ, SB3_CHECK_PY=PYV, SB3_HOME=HERE, C3_CHECK_PY=PYV, C3_VENDOR=os.path.join(ROOT, 'vendor', 'c3'),
           KLEDDAMAG_SRC='/Users/lucas/s17/kleddamag/bounds/4.66001/global_src', PYTHONDONTWRITEBYTECODE='1',
           OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', NUMBA_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def mk(name, classes, res):
    d = os.path.join(RUNS, name)
    shutil.rmtree(d, ignore_errors=True); os.makedirs(os.path.join(d, 'cert', 'ext'))
    json.dump(dict(classes=classes, description='sb3 e2e ' + name), open(os.path.join(d, 'root.json'), 'w'))
    open(os.path.join(d, 'events.jsonl'), 'w').write(json.dumps(dict(kind='result', res=dict(id='r', **res))) + '\n')
    return d


def run(args, d):
    p = subprocess.run(['nice', '-n', '19', PYF] + args, cwd=CODE, env=ENV, capture_output=True, text=True, timeout=900)
    return p.returncode, p.stdout[-600:] + p.stderr[-600:]


def certify(d):
    rc1, o1 = run([os.path.join(CODE, 'bnb_certify.py'), d, '--build'], d)
    rc2, o2 = run([os.path.join(CODE, 'bnb_certify.py'), d, '--verify'], d)
    rep = json.load(open(os.path.join(d, 'cert', 'verify_report.json'))) if os.path.exists(os.path.join(d, 'cert', 'verify_report.json')) else {}
    return rc2, rep, o2


def main():
    fam = json.load(open(os.path.join(tu.SB1, 'family.json')))
    atl = json.load(open(os.path.join(tu.SB1, 'atlas_all.json')))
    base = tu.node_from_conf(fam[1]['P'], fam[1]['L'])          # f10c4 shadow, +-0.01 / +-12 cells
    e1 = [c for c in atl if abs(c['L'] - 4.675530093604551) < 1e-9][0]
    e1n = tu.node_from_conf(e1['P'], e1['L'])
    out = []
    # U1: residual root, post-hoc upgrade
    d = mk('U1_posthoc', base, dict(status='residual'))
    rc, o = run([os.path.join(CODE, 'leaf_ext.py'), 'produce', d, '--kinds', 'semiburns'], d)
    rc, rep, o = certify(d)
    out.append(dict(test='U1_posthoc', expect='PASS', status=rep.get('status'), ext=rep.get('ext'), ok=rep.get('status') == 'PASS'))
    idx = [json.loads(l) for l in open(os.path.join(d, 'cert', 'ext', 'index.jsonl'))]
    rec = idx[-1]
    cert_raw = open(os.path.join(d, rec['cert']), 'rb').read()
    # U2: in-tree status
    d2 = mk('U2_intree', base, dict(status='excluded_semiburns', cert=rec['cert'], binding_sha256=rec['binding_sha256'],
                                    cert_sha256=rec['cert_sha256']))
    open(os.path.join(d2, rec['cert']), 'wb').write(cert_raw)
    rc, rep, o = certify(d2)
    out.append(dict(test='U2_intree', expect='PASS', status=rep.get('status'), ext=rep.get('ext'), ok=rep.get('status') == 'PASS'))
    # N1: stale certificate (g changed; record hash updated so only the content is wrong)
    c = json.loads(cert_raw); c['pieces'][0]['g'] = (c['pieces'][0]['g'] + 1) % 8
    raw = (json.dumps(c, indent=1, sort_keys=True) + '\n').encode()
    d3 = mk('N1_stale_g', base, dict(status='excluded_semiburns', cert=rec['cert'], binding_sha256=rec['binding_sha256'], cert_sha256=sha(raw)))
    open(os.path.join(d3, rec['cert']), 'wb').write(raw)
    rc, rep, o = certify(d3)
    out.append(dict(test='N1_stale_g', expect='INCOMPLETE', status=rep.get('status'), ext=rep.get('ext'), ok=rep.get('status') != 'PASS'))
    # N2: record binding changed
    d4 = mk('N2_binding', base, dict(status='excluded_semiburns', cert=rec['cert'], binding_sha256='0' * 64, cert_sha256=rec['cert_sha256']))
    open(os.path.join(d4, rec['cert']), 'wb').write(cert_raw)
    rc, rep, o = certify(d4)
    out.append(dict(test='N2_binding', expect='INCOMPLETE', status=rep.get('status'), ext=rep.get('ext'), ok=rep.get('status') != 'PASS'))
    # N3: E1 node, producer must not find a witness; the leaf stays residual (certifier: residual listed)
    d5 = mk('N3_E1', e1n, dict(status='residual'))
    rc, o = run([os.path.join(CODE, 'leaf_ext.py'), 'produce', d5, '--kinds', 'semiburns'], d5)
    ip = os.path.join(d5, 'cert', 'ext', 'index.jsonl')
    n_idx = len(open(ip).read().splitlines()) if os.path.exists(ip) else 0
    rc, rep, o = certify(d5)
    out.append(dict(test='N3_E1', expect='residual', status=rep.get('status'), residual=rep.get('residual'), index_lines=n_idx,
                    ok=(n_idx == 0 and rep.get('residual') == ['r'])))
    # N4: certificate path outside cert/ext
    d6 = mk('N4_path', base, dict(status='excluded_semiburns', cert='root.json', binding_sha256=rec['binding_sha256'],
                                  cert_sha256=sha(open(os.path.join(d6 if False else d, 'root.json'), 'rb').read())))
    rc, rep, o = certify(d6)
    out.append(dict(test='N4_path', expect='INCOMPLETE', status=rep.get('status'), ok=rep.get('status') != 'PASS'))
    # N5: witness re-bound to a node with square pi(3) shifted by 0.2 (binding and hash consistent)
    w = json.loads(cert_raw); j3 = int(w['pieces'][0]['pi']['3'])
    moved = copy.deepcopy(base)
    moved[j3]['box'] = [str(Q(v) + Q(1, 5)) if i < 2 else v for i, v in enumerate(moved[j3]['box'])]
    import sbh_ext
    txt = sbh_ext.export('r', moved, w['pieces']).encode()
    d7 = mk('N5_moved_sq3', moved, dict(status='excluded_semiburns', cert=rec['cert'], binding_sha256=sbh_ext.binding_sha256(moved),
                                        cert_sha256=sha(txt)))
    open(os.path.join(d7, rec['cert']), 'wb').write(txt)
    rc, rep, o = certify(d7)
    out.append(dict(test='N5_moved_sq3', expect='INCOMPLETE', status=rep.get('status'), ok=rep.get('status') != 'PASS'))
    bad = [r for r in out if not r['ok']]
    json.dump(out, open(os.path.join(ROOT, 'runs', 'e2e_untied.json'), 'w'), indent=1)
    print(json.dumps(dict(n=len(out), as_expected=len(out) - len(bad), results=[(r['test'], r['status'], r['ok']) for r in out])))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
