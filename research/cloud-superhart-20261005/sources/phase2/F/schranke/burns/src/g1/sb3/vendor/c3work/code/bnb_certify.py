"""Exact certificates for a class-refinement B&B run (bnb.py) and replay of its tree.

1. Tree replay (exact): starting from RUNDIR/root.json, every split node's children must equal
   split_children(parent classes, recorded split) exactly (rational boxes, integer chain
   indices, sign sets, counts k and n-k); hence the leaves cover the root claim.
2. Leaves:
   - 'empty': some class with n >= 1 has no legal centre for ANY angle of its chain: its box
     misses [r, T - r]^2 for r = exact conservative envelope radius of the chain's first
     interval (radii increase with the angle, so this is the smallest one).
   - excluded by weights w (library entry): certificate file per library entry with integer
     weights floor(w * 10^9); exact class minima (Kleddamag integer sweep with class box,
     per-sign chains) and the check sum_k n_k Gamma_k > M for every leaf listed.
   - 'residual': listed in the output (not excluded).
   - 'excluded_semi' / 'excluded_g10' (c3-adapter, leaf_ext.py; also 'residual' leaves upgraded through
     RUNDIR/cert/ext/index.jsonl): the leaf certificate is re-exported from the replayed node and compared
     byte-wise, its binding hash (sha256 of the class list) must match, then the external checkers run
     (a3a check_semi_handover.py paths A+B; g10 check_chain.py + g10_contain_exact.py).  Refused leaves are
     uncovered (or stay residual).  Report: RUNDIR/cert/ext_report.json.
Writes RUNDIR/cert/lib_<id>.json and RUNDIR/cert/summary.json.
Usage: KLEDDAMAG_SRC=... python3 bnb_certify.py RUNDIR [--build | --verify]
"""
if not __debug__:
    raise SystemExit('Run without -O')
import os, sys, json, hashlib, time, math
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

T = F(4675530093604551, 10**15); THI = F(20711, 50000); WIDTH = F(1, 6000); NFULL = 2486
LNAT = F(4613, 1000); A = LNAT / T; RDEN = 10**10; SCALE = 10**9


def full_chain():
    from interval_lp import make_intervals
    out = []
    for iv in make_intervals(0, THI, WIDTH):
        import exact_class_verify as ev
        t, B, H = ev.native_interval(iv['a'], iv['b'], A)
        out.append([str(iv['a']), str(iv['b']), str(t), str(B)])
    assert len(out) == NFULL
    return out


def split_children(classes, spl):
    i, dim, cut = spl
    c = classes[i]
    Aa = dict(c); Bb = dict(c)
    if dim == 's':
        assert sorted(c['signs']) == [-1, 1]
        Aa['signs'] = [1]; Bb['signs'] = [-1]
    elif dim == 't':
        assert c['k0'] < cut < c['k1']
        Aa['k1'] = cut; Bb['k0'] = cut
    else:
        bx = list(c['box']); cutF = F(cut)
        lo, hi = (F(bx[0]), F(bx[1])) if dim == 'x' else (F(bx[2]), F(bx[3]))
        assert lo < cutF < hi
        if dim == 'x':
            Aa['box'] = [bx[0], cut, bx[2], bx[3]]; Bb['box'] = [cut, bx[1], bx[2], bx[3]]
        else:
            Aa['box'] = [bx[0], bx[1], bx[2], cut]; Bb['box'] = [bx[0], bx[1], cut, bx[3]]
    out = []
    for k in range(c['n'] + 1):
        ch = [dict(x) for j, x in enumerate(classes) if j != i]
        if k:
            a = dict(Aa); a['n'] = k; ch.append(a)
        if c['n'] - k:
            b = dict(Bb); b['n'] = c['n'] - k; ch.append(b)
        out.append(ch)
    return out


def norm(classes):
    return sorted(json.dumps([[str(F(v)) for v in c['box']], c['k0'], c['k1'], sorted(c['signs']), c['n']]) for c in classes)


def load_run(rundir):
    root = json.load(open(os.path.join(rundir, 'root.json')))
    nodes = {'r': dict(id='r', parent=None, classes=root['classes'])}
    results = {}
    for line in open(os.path.join(rundir, 'events.jsonl')):
        e = json.loads(line)
        if e['kind'] == 'node':
            nodes[e['node']['id']] = e['node']
        else:
            results[e['res']['id']] = e['res']
    return root, nodes, results


def replay(root, nodes, results):
    """exact tree replay; returns list of leaf ids (with their result)."""
    leaves = []; stack = ['r']
    while stack:
        nid = stack.pop()
        r = results.get(nid)
        assert r is not None, 'node %s has no result (run incomplete)' % nid
        if r['status'] == 'split':
            kids = split_children(nodes[nid]['classes'], tuple(r['split']))
            for j, ch in enumerate(kids):
                cid = '%s.%d' % (nid, j)
                assert cid in nodes, 'missing child ' + cid
                assert norm(nodes[cid]['classes']) == norm(ch), 'child mismatch ' + cid
                stack.append(cid)
        else:
            leaves.append(nid)
    return leaves


def env_radius(k0, chain):
    import exact_class_verify as ev
    from verify_maxtilt_cert import check_interval
    a, b, t, B = (F(v) for v in chain[k0])
    H = check_interval(a, b, t, B, A, RDEN)
    return (LNAT / 2 - H) / A          # conservative envelope radius in T-units


def empty_class(c, chain):
    r = env_radius(c['k0'], chain)
    x0, x1, y0, y1 = (F(v) for v in c['box'])
    return max(r, x0) > min(T - r, x1) or max(r, y0) > min(T - r, y1)


def build(rundir):
    import numpy as np
    root, nodes, results = load_run(rundir)
    leaves = replay(root, nodes, results)
    groups = {}; empties = []; resid = []; other = []; overlaps = []; ext = []
    for nid in leaves:
        r = results[nid]
        if r['status'] in ('excluded_lib', 'excluded_lp'):
            groups.setdefault(r['lib'], []).append(nid)
        elif r['status'] == 'empty':
            empties.append(nid)
        elif r['status'] == 'overlap':
            overlaps.append([nid, r['pair']])
        elif r['status'] in ('excluded_semi', 'excluded_g10'):       # c3-adapter leaf types (leaf_ext.py)
            ext.append(nid)
        elif r['status'] == 'residual':
            resid.append(nid)
        else:
            other.append((nid, r['status']))
    os.makedirs(os.path.join(rundir, 'cert'), exist_ok=True)
    import pickle
    from untied_lp import untied_systems
    keep = set(pickle.load(open(os.environ['KEEP'], 'rb'))) if os.environ.get('KEEP') else None
    S, Sm, par = untied_systems(float(T), keep)
    chain = full_chain()
    for lid, ids in groups.items():
        w = np.load(os.path.join(rundir, 'lib', '%s.npy' % lid))
        ws = [0] * S.nsites; wr = [0] * S.ntrig
        for u, (kind, gi) in enumerate(S.gidx):
            v = int(math.floor(max(float(w[u]), 0.0) * SCALE))
            if kind == 'pt':
                ws[gi] = v
            else:
                wr[gi] = v
        cert = dict(kind='bnb-leaves', target=str(T), A=str(A), r_denominator=RDEN, weight_scale=SCALE,
                    base_certificate_sha256='280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5',
                    site_weights=ws, rule_weights=wr, chain=chain,
                    leaves=[dict(id=nid, classes=[dict(name=c['name'], n=c['n'], box=[str(F(v)) for v in c['box']], k0=c['k0'], k1=c['k1'], signs=sorted(c['signs'])) for c in nodes[nid]['classes']]) for nid in ids])
        json.dump(cert, open(os.path.join(rundir, 'cert', 'lib_%s.json' % lid), 'w'))
    import leaf_ext
    eb = leaf_ext.build_ext(rundir, nodes, results, leaves)     # addendum-11 style re-export check, no checkers
    summ = dict(leaves=len(leaves), groups={k: len(v) for k, v in groups.items()}, empty=empties, overlap=overlaps, residual=resid, other=other,
                ext=eb['ext'], ext_stale=eb['stale'])
    json.dump(summ, open(os.path.join(rundir, 'cert', 'summary.json'), 'w'), indent=1)
    print('leaves', len(leaves), 'weight groups', len(groups), 'empty', len(empties), 'residual', len(resid), 'other', other,
          'ext', len(eb['ext']), 'ext_stale', len(eb['stale']))


def verify(rundir):
    import exact_box as xb
    from verify_untied import untied_data
    from verify_maxtilt_cert import check_interval, BASE_SHA
    base_path = os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')
    base_raw = open(base_path, 'rb').read()
    assert hashlib.sha256(base_raw).hexdigest() == BASE_SHA
    base = json.loads(base_raw)
    root, nodes, results = load_run(rundir)
    leaves = replay(root, nodes, results)
    summ = json.load(open(os.path.join(rundir, 'cert', 'summary.json')))
    covered = set(); report = dict(groups={}, empty=[], residual=summ['residual'])
    chain_checked = None
    for fn in sorted(os.listdir(os.path.join(rundir, 'cert'))):
        if not fn.startswith('lib_'):
            continue
        cert = json.load(open(os.path.join(rundir, 'cert', fn)))
        assert F(cert['target']) == T and F(cert['A']) == A
        chain = [[F(v) for v in e] for e in cert['chain']]
        if chain_checked is None:
            cur = F(0); Hs = []
            for (a, b, t, B) in chain:
                assert a == cur and a < b
                Hs.append(check_interval(a, b, t, B, A, cert['r_denominator']))
                cur = b
            assert cur == THI and THI * THI + 2 * THI > 1
            chain_checked = (chain, Hs)
        else:
            assert chain == chain_checked[0]
        Hs = chain_checked[1]
        data, mdata, M = untied_data(base, cert['site_weights'], cert['rule_weights'])
        cache = {}; ok_all = True; worst = None
        for lf in cert['leaves']:
            nid = lf['id']
            assert norm(lf['classes']) == norm(nodes[nid]['classes']), 'leaf classes differ from tree'
            tot = 0
            for c in lf['classes']:
                key = json.dumps([c['box'], c['k0'], c['k1'], c['signs']])
                if key not in cache:
                    X0, X1, Y0, Y1 = (F(v) for v in c['box'])
                    bn = (A * X0, A * X1, A * Y0, A * Y1); bm = (LNAT - A * X1, LNAT - A * X0, A * Y0, A * Y1)
                    g = None
                    for sg in c['signs']:
                        dat, bx = (data, bn) if sg == 1 else (mdata, bm)
                        for k in range(c['k0'], c['k1']):
                            a, b, t, B = chain[k]
                            m = xb.min_units(dat, t, B, Hs[k], bx)
                            if m is not None:
                                g = m if g is None else min(g, m)
                    cache[key] = g
                g = cache[key]
                assert g is not None, 'empty class in a weight-excluded leaf (should be an empty leaf)'
                tot += c['n'] * g
            ok = tot > M
            ok_all &= ok
            covered.add(nid) if ok else None
            sp = tot - M
            worst = sp if worst is None else min(worst, sp)
        report['groups'][fn] = dict(leaves=len(cert['leaves']), budget=M, all_pass=ok_all, min_surplus=worst,
                                    sha256=hashlib.sha256(open(os.path.join(rundir, 'cert', fn), 'rb').read()).hexdigest())
        print(fn, 'leaves', len(cert['leaves']), 'PASS' if ok_all else 'FAIL', 'min surplus', worst, flush=True)
    for nid in summ['empty']:
        cl = nodes[nid]['classes']
        chain = chain_checked[0] if chain_checked else [[F(v) for v in e] for e in full_chain()]
        assert any(c['n'] >= 1 and empty_class(c, [[str(v) for v in e] for e in chain]) for c in cl), 'not empty ' + nid
        covered.add(nid); report['empty'].append(nid)
    from pair_overlap import forced_overlap
    chain_s = chain_checked[0] if chain_checked else [[F(v) for v in e] for e in full_chain()]
    report['overlap'] = []
    for nid, (i, j) in summ.get('overlap', []):
        cl = nodes[nid]['classes']; ci, cj = cl[i], cl[j]
        assert (i != j) or ci['n'] >= 2
        assert ci['n'] >= 1 and cj['n'] >= 1
        ok, gap = forced_overlap(ci['box'], chain_s[ci['k0']][0], chain_s[ci['k1'] - 1][1], ci['signs'],
                                 cj['box'], chain_s[cj['k0']][0], chain_s[cj['k1'] - 1][1], cj['signs'])
        assert ok, 'overlap not forced ' + nid
        covered.add(nid); report['overlap'].append([nid, [i, j], str(gap)])
    import leaf_ext
    ext_cov, ext_rep = leaf_ext.verify_ext(rundir, nodes, results, leaves)
    covered |= ext_cov
    report['ext'] = ext_rep['summary']; report['ext_refused'] = ext_rep['refused']
    report['ext_report_sha256'] = hashlib.sha256(open(os.path.join(rundir, 'cert', 'ext_report.json'), 'rb').read()).hexdigest()
    report['residual'] = [nid for nid in summ['residual'] if nid not in ext_cov]
    unc = [nid for nid in leaves if nid not in covered and nid not in report['residual']]
    report['uncovered_nonresidual'] = unc
    report['status'] = 'PASS' if not unc else 'INCOMPLETE'
    json.dump(report, open(os.path.join(rundir, 'cert', 'verify_report.json'), 'w'), indent=1, default=str)
    print('STATUS', report['status'], 'leaves', len(leaves), 'covered', len(covered), 'residual', len(report['residual']), 'uncovered', len(unc),
          'ext', report['ext'])


if __name__ == '__main__':
    if '--build' in sys.argv:
        build(sys.argv[1])
    else:
        verify(sys.argv[1])
