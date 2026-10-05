"""End-to-end test of the TIED leaf 'excluded_semiburns_tied' inside the PATCHED tbnb_certify.py (chainfix v2 + d1 patch
+ deliver/tbnb_certify_ext_semiburns.patch, copy in vendor/sbx_e3) on a REAL replayed tree: e3's run e2e/e3_f11c3r1
(86 exact family splits; its 4 excluded_g10 leaf results are dropped here, those leaves stay open).
Below a rim sibling S the member window kid K is carved out by exact tied splits (tbnb split_children_tied; every
child logged; complements stay open), the tied SEMI-Burns certificate of K is produced (tsb.produce on K's logged
classes) and registered (U1: post-hoc index.jsonl upgrade of a residual leaf; U2: in-tree status); negative
controls: N1 tampered witness (record hash updated), N2 record binding changed, N3 certificate of K registered for
a complement kid.  Then tbnb_certify.py RUNDIR --verify --partial.
usage: e2e_tied.py SIB_ID   (exit 0 iff all expectations hold)"""
import os, sys, json, shutil, subprocess, hashlib, math, copy
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from fractions import Fraction as F
import subnode, tsb
import sbh_core as SB
import replay_siblings as RS

E3 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim'
PYV = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
SBX = os.path.join(ROOT, 'vendor', 'sbx_e3')
ENV = dict(os.environ, TSB_HOME=HERE, TSB_CHECK_PY=PYV, TG10_CHECK_PY=PYV, TG10_HOME=os.path.join(E3, 'code'),
           KLEDDAMAG_SRC='/Users/lucas/s17/kleddamag/bounds/4.66001/global_src', PYTHONDONTWRITEBYTECODE='1',
           OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', NUMBA_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1')
split_children_tied = RS.split_children_tied


def sha(b):
    return hashlib.sha256(b).hexdigest()


def windows(classes, conf, dpos=F(1, 100), dk=12):
    """per class index: list of windows [x0,x1,y0,y1,k0,k1,count] (merged when overlapping), exact"""
    m = subnode.match(conf, classes)
    assert m is not None, 'member not in the sibling'
    W = {}
    for k, i, ims in m:
        c = classes[k]; x0, x1, y0, y1 = (F(str(v)) for v in c['box']); k0, k1 = int(c['k0']), int(c['k1'])
        im = ims[0]
        w = [max(x0, im[1] - dpos), min(x1, im[1] + dpos), max(y0, im[2] - dpos), min(y1, im[2] + dpos),
             max(k0, math.floor(im[3] * 6000) - dk), min(k1, math.ceil(im[3] * 6000) + dk), 1]
        w[5] = max(w[5], w[4] + 1)
        W.setdefault(k, []).append(w)
    for k, ws in W.items():
        merged = True
        while merged:
            merged = False
            for a in range(len(ws)):
                for b in range(a + 1, len(ws)):
                    p, q = ws[a], ws[b]
                    if p[0] <= q[1] and q[0] <= p[1] and p[2] <= q[3] and q[2] <= p[3] and p[4] <= q[5] and q[4] <= p[5]:
                        ws[a] = [min(p[0], q[0]), max(p[1], q[1]), min(p[2], q[2]), max(p[3], q[3]), min(p[4], q[4]), max(p[5], q[5]), p[6] + q[6]]
                        del ws[b]; merged = True; break
                if merged:
                    break
    return W


def carve(classes, W):
    """sequence of (split, chosen child index) from `classes` to the window kid; W: class index -> windows"""
    C = [dict(c) for c in classes]; A = [list(W.get(i, [])) for i in range(len(C))]
    steps = []
    while True:
        done = True
        for i, c in enumerate(C):
            ws = A[i]
            x0, x1, y0, y1 = (F(str(v)) for v in c['box']); k0, k1 = int(c['k0']), int(c['k1']); n = int(c['n'])
            assert sum(w[6] for w in ws) == n
            spl = None; k = None; wa = wb = None
            if len(ws) > 1:
                for dim, lo_i, hi_i, clo, chi in (('x', 0, 1, x0, x1), ('y', 2, 3, y0, y1), ('t', 4, 5, k0, k1)):
                    for w in ws:
                        v = w[hi_i]
                        left = [u for u in ws if u[hi_i] <= v]; right = [u for u in ws if u[lo_i] >= v]
                        if left and right and len(left) + len(right) == len(ws) and clo < v < chi:
                            spl = [i, dim, int(v) if dim == 't' else str(v)]; k = sum(u[6] for u in left); wa, wb = left, right
                            break
                    if spl:
                        break
                assert spl, 'windows of class %d not separable by one axis cut' % i
            elif len(ws) == 1:
                w = ws[0]
                if x0 < w[0]:
                    spl, k = [i, 'x', str(w[0])], 0
                elif w[1] < x1:
                    spl, k = [i, 'x', str(w[1])], n
                elif y0 < w[2]:
                    spl, k = [i, 'y', str(w[2])], 0
                elif w[3] < y1:
                    spl, k = [i, 'y', str(w[3])], n
                elif k0 < w[4]:
                    spl, k = [i, 't', int(w[4])], 0
                elif w[5] < k1:
                    spl, k = [i, 't', int(w[5])], n
                if spl:
                    wa, wb = (ws, []) if k == n else ([], ws)
            if spl is None:
                continue
            kids = split_children_tied([dict(x) for x in C], tuple(spl))
            steps.append((spl, k, kids))
            ch = kids[k]
            # windows follow the classes: split class removed, A_ (k squares, left) then B_ (n-k, right) appended
            A2 = [A[j] for j in range(len(C)) if j != i]
            if k:
                A2.append(wa)
            if n - k:
                A2.append(wb)
            C = [dict(x, box=[str(F(str(v))) for v in x['box']]) for x in ch]; A = A2
            done = False
            break
        if done:
            return steps, C


def build_run(name, sid, drop_ids=()):
    src = os.path.join(E3, 'e2e', 'e3_f11c3r1'); d = os.path.join(ROOT, 'runs', 'e2e_tied', name)
    shutil.rmtree(d, ignore_errors=True); os.makedirs(os.path.join(d, 'cert', 'ext'))
    shutil.copy(os.path.join(src, 'root.json'), d)
    nodes = {}; lines = []
    for l in open(os.path.join(src, 'events.jsonl')):
        e = json.loads(l)
        if e['kind'] == 'node':
            nodes[e['node']['id']] = e['node']
        elif e['res'].get('status') == 'excluded_g10':
            continue                                     # e3's g10 leaves: left open in this test
        lines.append(l.rstrip('\n'))
    return d, nodes, lines


def certify(d):
    p = subprocess.run(['nice', '-n', '19', PYV, os.path.join(SBX, 'tbnb_certify.py'), d, '--verify', '--partial'], cwd=SBX, env=ENV,
                       capture_output=True, text=True, timeout=3000)
    rep = json.load(open(os.path.join(d, 'cert', 'report.json'))) if os.path.exists(os.path.join(d, 'cert', 'report.json')) else {}
    return p.returncode, rep, (p.stdout[-400:] + p.stderr[-800:])


def main():
    sid = sys.argv[1]
    confs = {json.loads(l)['id']: json.loads(l) for l in open(os.path.join(E3, 'runs', 'conf_f11c3r1.jsonl'))}
    d0, nodes, lines = build_run('base', sid)
    S = nodes[sid]['classes']
    cf = subnode.load_conf(confs[sid])
    W = windows(S, cf)
    steps, K = carve(S, W)
    # event lines for the carve
    add = []; pid = sid; depth = int(nodes[sid]['depth'])
    for spl, k, kids in steps:
        add.append(json.dumps(dict(kind='result', res=dict(id=pid, status='split', split=spl, op='sb3-carve'))))
        for j, ch in enumerate(kids):
            add.append(json.dumps(dict(kind='node', node=dict(id='%s.%d' % (pid, j), parent=pid, depth=depth + 1,
                                                                classes=[dict(x, box=[str(F(str(v))) for v in x['box']]) for x in ch]))))
        pid = '%s.%d' % (pid, k); depth += 1
    kid = pid
    comp = '%s.%d' % (sid, 1 - steps[0][1]) if len(steps[0][2]) > 1 and steps[0][1] in (0, 1) else None
    ok, rr, txt = tsb.produce(kid, K, max_surv=500, time_limit=120)
    out = dict(sibling=sid, splits=len(steps), kid=kid[-40:], tsb=dict(ok=ok, nsurv=rr.get('nsurv'), cpu=rr.get('cpu'), reason=rr.get('reason')))
    print(json.dumps(out), flush=True)
    assert ok
    rel = 'cert/ext/tsb_%s.json' % hashlib.sha1(kid.encode()).hexdigest()[:24]
    b = json.loads(txt)['binding_sha256']
    res = []

    def run(name, status_line, cert_bytes, index_line=None, expect_ok=True, leaf=kid):
        d = os.path.join(ROOT, 'runs', 'e2e_tied', name)
        shutil.rmtree(d, ignore_errors=True); os.makedirs(os.path.join(d, 'cert', 'ext'))
        shutil.copy(os.path.join(d0, 'root.json'), d)
        open(os.path.join(d, 'events.jsonl'), 'w').write('\n'.join(lines + add + [status_line]) + '\n')
        open(os.path.join(d, rel), 'wb').write(cert_bytes)
        if index_line:
            open(os.path.join(d, 'cert', 'ext', 'index.jsonl'), 'w').write(json.dumps(index_line) + '\n')
        rc, rep, tail = certify(d)
        ents = [e for e in rep.get('semiburns_tied', []) if e['id'] == leaf]
        got = bool(ents and ents[0].get('ok'))
        r = dict(test=name, exit=rc, status=rep.get('status'), leaf_ok=got, reason=(ents[0].get('reason') if ents else None),
                 other=len(rep.get('other', [])), open=len(rep.get('open', [])) if isinstance(rep.get('open'), list) else rep.get('open'),
                 ok=(rc == 0 and got == expect_ok))
        res.append(r); print(json.dumps(r)[:400], flush=True)
        if rc != 0:
            print(tail)
    raw = txt.encode()
    rec = dict(id=kid, status='excluded_semiburns_tied', cert=rel, binding_sha256=b, cert_sha256=sha(raw))
    run('U1_posthoc', json.dumps(dict(kind='result', res=dict(id=kid, status='residual'))), raw, rec, True)
    run('U2_intree', json.dumps(dict(kind='result', res=dict(rec))), raw, None, True)
    c = json.loads(txt); c['survivors'][0]['semi']['pieces'][0]['g'] = (c['survivors'][0]['semi']['pieces'][0]['g'] + 1) % 8
    raw2 = (json.dumps(c, indent=1, sort_keys=True) + '\n').encode()
    run('N1_tampered_witness', json.dumps(dict(kind='result', res=dict(rec, cert_sha256=sha(raw2)))), raw2, None, False)
    run('N2_binding', json.dumps(dict(kind='result', res=dict(rec, binding_sha256='0' * 64))), raw, None, False)
    # N3: K's certificate registered for the first complement kid of the last carve step (different node content)
    lastp = kid.rsplit('.', 1)[0]; kk = int(kid.rsplit('.', 1)[1]); other = '%s.%d' % (lastp, 1 - kk if kk in (0, 1) else 0)
    rec3 = dict(rec, id=other)
    run('N3_wrong_node', json.dumps(dict(kind='result', res=dict(rec3))), raw, None, False, leaf=other)
    bad = [r for r in res if not r['ok']]
    json.dump(dict(build=out, results=res), open(os.path.join(ROOT, 'runs', 'e2e_tied.json'), 'w'), indent=1)
    print(json.dumps(dict(n=len(res), as_expected=len(res) - len(bad))))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
