"""Exact certification of a tied class B&B run (tbnb.py).

1. Root cases (rule 'corner_zones'): the case list is recomputed from the rule and compared
   exactly; the zone lemma is checked in exact arithmetic:
   - two centres in the two zones of one corner (x in [D, D+W], y in [1/2, D] and the mirror)
     differ by at most D+W-1/2 in each coordinate, and 2 (D+W-1/2)^2 < 1;
   - two centres in one zone: W^2 + (D-1/2)^2 < 1;
   - a corner square (centre in [1/2, D]^2) and a zone centre: (D+W-1/2)^2 + (D-1/2)^2 < 1;
   non-overlapping unit squares have centre distance >= 1 (inscribed discs), and every centre
   has distance >= 1/2 to each wall.  Hence at most one square lies in the zones of a corner,
   none at an occupied corner.
2. Tree replay: every split node's children equal split_children_tied(parent, split) exactly.
3. Leaves: 'empty' (exact envelope radius of the first chain interval, as bnb_certify);
   'excluded_lp' / 'excluded_lib': one tied class-profile certificate per leaf (weights of the
   recorded library entry, integer at scale 10^9), verified by verify_classprofile.py (exact),
   optionally replayed by verify_box.js;  'residual': listed.
   'excluded_g10' (d1-tied-g10, tg10_ext.py; also 'residual' leaves upgraded through RUNDIR/cert/ext/index.jsonl):
   tied g10 leaf certificate RUNDIR/cert/ext/tg10_<fname(id)>.json, bound by content (sha256 of the canonical class
   list of the REPLAYED node) and checked by the independent checker check_tg10.py (D4 image cover, n2 nogood
   proofs, coverage search, g10_contain_exact.py + check_chain.py per survivor piece, target U_hi); only with
   --verify; a refused leaf is listed under 'other' (status INCOMPLETE).
   'excluded_semiburns_tied' (sb3-handover, tsb_ext.py; also via RUNDIR/cert/ext/index.jsonl for 'residual' leaves):
   tied SEMI-Burns leaf certificate RUNDIR/cert/ext/tsb_<fname(id)>.json, bound by content to the REPLAYED node and
   checked by the independent checker check_tsb.py (D4 image cover, n2 nogood proofs, coverage search incl. core-first
   partial survivors, SEMI-Burns witness per survivor by path B sbh_check.py); only with --verify; a refused leaf is
   listed under 'other'.
Usage: KLEDDAMAG_SRC=... python3 tbnb_certify.py RUNDIR [--build] [--verify] [--js]
"""
if not __debug__:
    raise SystemExit('Run without -O')
from tbnb_names import fname
import os, sys, json, hashlib, subprocess, time
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

T = F(4675530093604551, 10**15); THI = F(20711, 50000); WIDTH = F(1, 6000); NFULL = 2486
LNAT = F(4613, 1000); A = LNAT / T


def full_chain():
    from interval_lp import make_intervals
    import exact_class_verify as ev
    out = []
    for iv in make_intervals(0, THI, WIDTH):
        t, B, H = ev.native_interval(iv['a'], iv['b'], A)
        out.append([iv['a'], iv['b'], t, B])
    assert len(out) == NFULL and out[0][0] == 0 and out[-1][1] == THI
    for i in range(NFULL - 1):
        assert out[i][1] == out[i + 1][0]
    return out


def norm(classes):
    return sorted(json.dumps([[str(F(v)) for v in c['box']], c['k0'], c['k1'], c['n']]) for c in classes)


def corner_zone_cases(rule):
    D, W = F(rule['D']), F(rule['W']); p = rule['profile']
    assert 2 * (D + W - F(1, 2)) ** 2 < 1
    assert W ** 2 + (D - F(1, 2)) ** 2 < 1
    assert (D + W - F(1, 2)) ** 2 + (D - F(1, 2)) ** 2 < 1
    assert F(1, 2) < D and W > 0 and D + W < T - D - W
    cases = []
    hmax = 4 - p['corner']
    for hL in range(hmax + 1):
        for hR in range(hmax + 1 - hL):
            h = hL + hR
            if h > p['side']:
                continue
            c = [dict(box=[D, T - D, D, T - D], n=p['interior'])]
            if p['corner']:
                c.append(dict(box=[0, D, 0, D], n=p['corner']))
            if hL:
                c.append(dict(box=[D, D + W, 0, D], n=hL))
            if hR:
                c.append(dict(box=[T - D - W, T - D, 0, D], n=hR))
            if p['side'] - h:
                c.append(dict(box=[D + W, T - D - W, 0, D], n=p['side'] - h))
            for x in c:
                x.update(k0=0, k1=NFULL)
            cases.append([x for x in c if x['n'] > 0])
    return cases


def is_sym_square(c):
    x0, x1, y0, y1 = (F(v) for v in c['box'])
    return x0 == y0 and x1 == y1 and x0 + x1 == T and x0 < x1


def split_children_tied(classes, spl):
    i, dim, cut = spl
    c = classes[i]
    if dim == 'q':
        # quadrant reduction (ONE child): class i is a D4-symmetric square piece P = [a, T-a]^2, a < T/2;
        # the child replaces P by the closed quadrant Q = [a, T/2]^2 with the same n, chain and signs.
        # Validity: a square with a D4 image of centre p in P and canonical angle in the chain has, in
        # centre coordinates (u, v) = p - (T/2, T/2) with |u|, |v| <= T/2 - a, a rotation image
        # (u,v), (-v,u), (-u,-v) or (v,-u) with both coordinates <= 0, i.e. in Q; rotations by multiples
        # of 90 degrees keep theta mod 90 and hence the canonical angle.  So every square of (P, chain)
        # is a square of (Q, chain): the child's claim follows from the node's claim.
        assert is_sym_square(c)
        a0 = F(c['box'][0]); assert a0 < T / 2
        Q = dict(c); Q['box'] = [str(a0), str(T / 2), str(a0), str(T / 2)]; Q['name'] = c.get('name', 'c') + '.q'
        return [[dict(x) for j, x in enumerate(classes) if j != i] + [Q]]
    if dim == 'a':
        R = F(cut); assert is_sym_square(c)
        a0 = F(c['box'][0]); assert a0 < R < T / 2
        A_ = dict(c); A_['box'] = [a0, T - a0, a0, R]
        B_ = dict(c); B_['box'] = [R, T - R, R, T - R]
    elif dim == 't':
        assert c['k0'] < cut < c['k1']
        A_ = dict(c); A_['k1'] = cut
        B_ = dict(c); B_['k0'] = cut
    else:
        bx = [F(v) for v in c['box']]; cutF = F(cut)
        lo, hi = (bx[0], bx[1]) if dim == 'x' else (bx[2], bx[3])
        assert lo < cutF < hi
        A_ = dict(c); B_ = dict(c)
        if dim == 'x':
            A_['box'] = [bx[0], cutF, bx[2], bx[3]]; B_['box'] = [cutF, bx[1], bx[2], bx[3]]
        else:
            A_['box'] = [bx[0], bx[1], bx[2], cutF]; B_['box'] = [bx[0], bx[1], cutF, bx[3]]
    out = []
    for k in range(c['n'] + 1):
        ch = [dict(x) for j, x in enumerate(classes) if j != i]
        if k:
            a = dict(A_); a['n'] = k; ch.append(a)
        if c['n'] - k:
            b = dict(B_); b['n'] = c['n'] - k; ch.append(b)
        out.append(ch)
    return out


def load(rundir):
    root = json.load(open(os.path.join(rundir, 'root.json')))
    nodes = {}; results = {}
    for line in open(os.path.join(rundir, 'events.jsonl')):
        try:
            e = json.loads(line)
        except ValueError:
            continue          # a truncated last line of a copied running log (the node stays open)
        if e['kind'] == 'node':
            nodes[e['node']['id']] = e['node']
        else:
            results[e['res']['id']] = e['res']
    return root, nodes, results


def replay(root, nodes, results, partial=False):
    leaves = []; openn = []
    r = results.get('r')
    assert r is not None
    if 'cases' in root:
        assert r['status'] == 'cases'
        rule = root['case_rule']; assert rule['type'] == 'corner_zones'
        exp = corner_zone_cases(rule)
        assert len(exp) == len(root['cases']) == r['n']
        assert sorted(norm(c) for c in exp) == sorted(norm(c) for c in root['cases']), 'case list differs from the rule'
        for j, cl in enumerate(root['cases']):
            assert norm(nodes['r.%d' % j]['classes']) == norm(cl)
        assert all(sum(c['n'] for c in cl) == 17 for cl in root['cases']), 'case profile sum != 17'
        stack = ['r.%d' % j for j in range(len(root['cases']))]
    else:
        assert sum(c['n'] for c in nodes['r']['classes']) == 17, 'root profile sum != 17'
        stack = ['r']
    while stack:
        nid = stack.pop()
        res = results.get(nid)
        if res is None and partial:
            openn.append(nid); continue
        assert res is not None, 'node %s has no result (run incomplete)' % nid
        if res['status'] == 'split':
            kids = split_children_tied(nodes[nid]['classes'], tuple(res['split']))
            for j, ch in enumerate(kids):
                cid = '%s.%d' % (nid, j)
                assert cid in nodes, 'missing child ' + cid
                assert norm(nodes[cid]['classes']) == norm(ch), 'child mismatch ' + cid
                stack.append(cid)
        else:
            leaves.append(nid)
    if partial:
        return leaves, openn
    return leaves


def leaf_spec(nid, classes, chain):
    cls = []
    for c in classes:
        cls.append(dict(name=c.get('name', 'c'), n=c['n'], box=[str(F(v)) for v in c['box']],
                        t0=str(chain[c['k0']][0]), t1=str(chain[c['k1'] - 1][1]),
                        coverage='tied piece of B&B leaf %s: every square of the class has a D4 image in this box '
                                 'with tan(theta/2) in [t0, t1] (tree replay, tbnb_certify.py)' % nid))
    return dict(name=nid, description='tied B&B leaf %s' % nid, classes=cls)


def build(rundir, do_verify, do_js, partial=False):
    import numpy as np
    import run_classprofile as rc
    root, nodes, results = load(rundir)
    if partial:
        leaves, openn = replay(root, nodes, results, partial=True)
        print('PARTIAL: open nodes', len(openn), flush=True)
    else:
        leaves = replay(root, nodes, results); openn = []
    chain = full_chain()
    os.makedirs(os.path.join(rundir, 'cert'), exist_ok=True)
    rep = dict(leaves=len(leaves), empty=[], excluded=[], residual=[], other=[])
    if 'case_rule' in root:
        rep['tbnb_profile'] = root['case_rule']['profile']
        rep['root_sha256'] = hashlib.sha256(open(os.path.join(rundir, 'root.json'), 'rb').read()).hexdigest()
    base = os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')
    import tg10_ext
    g10idx = tg10_ext.index(rundir)
    import tsb_ext                                                   # sb3-handover: tied SEMI-Burns leaves
    tsbidx = tsb_ext.index(rundir)
    for nid in sorted(leaves):
        r = results[nid]; cl = nodes[nid]['classes']
        g10rec = tg10_ext.record_for(rundir, nid, r, g10idx)
        if g10rec is not None:
            ent = tg10_ext.verify_leaf(rundir, nid, cl, g10rec) if do_verify else dict(id=nid, cert=g10rec.get('cert'), ok=None)
            rep.setdefault('g10_tied', []).append(ent)
            if do_verify and not ent['ok']:
                rep['other'].append([nid, 'excluded_g10 refused: %s' % ent.get('reason')])
            continue
        tsbrec = tsb_ext.record_for(rundir, nid, r, tsbidx)
        if tsbrec is not None:
            ent = tsb_ext.verify_leaf(rundir, nid, cl, tsbrec) if do_verify else dict(id=nid, cert=tsbrec.get('cert'), ok=None)
            rep.setdefault('semiburns_tied', []).append(ent)
            if do_verify and not ent['ok']:
                rep['other'].append([nid, 'excluded_semiburns_tied refused: %s' % ent.get('reason')])
            continue
        if r['status'] == 'empty':
            import bnb_certify as bc
            chs = [[str(v) for v in e] for e in chain]
            ok = any(c['n'] >= 1 and bc.empty_class(c, chs) for c in cl)
            assert ok, 'not empty ' + nid
            rep['empty'].append(nid); continue
        if r['status'] in ('thm_MT23', 'thm_TT14', 'thm_FT4'):
            from tbnb_thm import theorem_leaf, THEOREMS
            got = theorem_leaf(cl, lambda k1: chain[k1 - 1][1])
            assert got is not None, 'theorem leaf condition fails ' + nid
            rep.setdefault('theorem', []).append([nid, got]); continue
        if r['status'] not in ('excluded_lp', 'excluded_lib'):
            (rep['residual'] if r['status'] == 'residual' else rep['other']).append([nid, r['status']])
            continue
        w = np.load(os.path.join(rundir, 'lib', '%s.npy' % fname(r['lib'])))

        class LPW:
            pass
        lpw = LPW(); lpw.w = w
        spec = leaf_spec(nid, cl, chain)
        out = os.path.join(rundir, 'cert', 'leaf_%s_cert.json' % fname(nid))
        # chain width of the LP that excluded the leaf (library checks use the fine chain)
        width = F(r.get('width', str(WIDTH))) if r['status'] == 'excluded_lp' else WIDTH
        # always rebuild the certificate from the replayed node and its weights and compare it with
        # an existing file (review S1: node ids are reused after pruning); on any difference the file
        # and its verification outputs are replaced
        tmp = out + '.tmp'
        rc.export(spec, lpw, width, 10**9, tmp)
        if os.path.exists(out) and open(out, 'rb').read() == open(tmp, 'rb').read():
            os.remove(tmp)
        else:
            for suf in ('_verify.json', '_js_out.json', '_cert_js.json'):
                q = out.replace('_cert.json', suf)
                if os.path.exists(q):
                    os.remove(q)
            os.replace(tmp, out)
        ent = dict(id=nid, lib=r['lib'], cert=os.path.basename(out),
                   cert_sha256=hashlib.sha256(open(out, 'rb').read()).hexdigest())
        rep['excluded'].append(ent)
    if do_verify:
        # exact verification of all leaf certificates in one batch (class minima shared per weights)
        todo = sorted((e for e in rep['excluded'] if not os.path.exists(os.path.join(rundir, 'cert', e['cert'].replace('_cert.json', '_verify.json')))),
                      key=lambda e: e['lib'])
        if todo:
            subprocess.run([sys.executable, 'verify_classprofile_batch.py'] + [os.path.join(rundir, 'cert', e['cert']) for e in todo])
        for ent in rep['excluded']:
            v = json.load(open(os.path.join(rundir, 'cert', ent['cert'].replace('_cert.json', '_verify.json'))))
            assert v['certificate_sha256'] == ent['cert_sha256']
            ent.update(exact=v['status'], surplus=v['surplus'])
    frac = float(os.environ.get('JS_SAMPLE', '1'))

    def js_selected(nid):
        # deterministic sample (all depth-1 leaves, plus a hash-selected fraction of the others)
        return nid.count('.') <= 1 or int(hashlib.sha1(nid.encode()).hexdigest()[:8], 16) / 2 ** 32 < frac
    rep['js_sample'] = frac
    for ent in rep['excluded']:
        out = os.path.join(rundir, 'cert', ent['cert'])
        if do_js and js_selected(ent['id']):
            jo = out.replace('_cert.json', '_js_out.json')
            jin = out.replace('_cert.json', '_cert_js.json')
            if not os.path.exists(jin):
                c = json.load(open(out)); c['normalized_target'] = c['target']; json.dump(c, open(jin, 'w'))
            hin = hashlib.sha256(open(jin, 'rb').read()).hexdigest()
            if os.path.exists(jo) and json.load(open(jo)).get('certificate_sha256') != hin:
                os.remove(jo)          # JS output of another certificate (e.g. imported from the server): discard
            if not os.path.exists(jo):
                if os.environ.get('JS_RUN', '1') != '1':
                    ent['js'] = 'pending'; continue      # JS replay offloaded (server), result not yet imported
                subprocess.run(['node', 'verify_box.js', jin, jo], capture_output=True, text=True)
            j = json.load(open(jo))
            assert j.get('certificate_sha256') == hin, 'JS output does not belong to this certificate ' + jo
            ent.update(js=j['status'], js_surplus=j['surplus'])
            if do_verify:
                v = json.load(open(out.replace('_cert.json', '_verify.json')))
                ent['js_match'] = (j['status'] == v['status'] and int(j['surplus']) == v['surplus']
                                   and [int(x) for x in j['class_minima']] == [c['gamma'] for c in v['classes']])
    allok = all(e.get('exact') == 'PASS' for e in rep['excluded']) if do_verify else None
    rep['open'] = openn
    if rep.get('theorem'):
        # theorem leaves rest on the separately verified tilt certificates: pin them (SHA-256, parameter)
        from tbnb_thm import THEOREMS
        cdir = os.environ.get('THM_CERT_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'thm_certs'))
        rep['theorem_certs'] = {}
        for name in sorted(set(t for _, t in rep['theorem'])):
            th = THEOREMS[name]; fn = os.path.join(cdir, th['cert'])
            raw = open(fn, 'rb').read(); h = hashlib.sha256(raw).hexdigest()
            assert h == th['sha256'], 'theorem certificate hash ' + fn
            if th.get('verify'):
                vf = json.load(open(os.path.join(cdir, th['verify'])))
                assert vf['status'] == 'PASS' and vf['certificate_sha256'] == h, 'theorem verification ' + th['verify']
            assert th['key'] is None or F(json.loads(raw)[th['key']]) == th['t'], 'theorem parameter ' + fn
            rep['theorem_certs'][name] = dict(file=th['cert'], sha256=h)
        print('THEOREM leaves', len(rep['theorem']), rep['theorem_certs'], flush=True)
    for fn_ in ('events.jsonl', 'root.json'):
        rep[fn_.replace('.', '_') + '_sha256'] = hashlib.sha256(open(os.path.join(rundir, fn_), 'rb').read()).hexdigest()
    rep['status'] = ('PASS' if allok and not rep['residual'] and not rep['other'] and not openn else 'INCOMPLETE') if do_verify else 'BUILT'
    json.dump(rep, open(os.path.join(rundir, 'cert', 'report.json'), 'w'), indent=1)
    print('STATUS', rep['status'], 'leaves', len(leaves), 'excluded', len(rep['excluded']), 'empty', len(rep['empty']),
          'g10_tied', [(e['id'], e['ok']) for e in rep.get('g10_tied', [])],
          'semiburns_tied', [(e['id'][:40], e['ok']) for e in rep.get('semiburns_tied', [])],
          'residual', len(rep['residual']), 'other', rep['other'], flush=True)


if __name__ == '__main__':
    build(sys.argv[1], '--verify' in sys.argv, '--js' in sys.argv, '--partial' in sys.argv)
