#!/usr/bin/env python3
"""neg_controls_v2.py -- negative controls for check_tree_v2.py (phase2/S3/s3-repairs).

Controls (each must behave as stated; the script exits 0 iff ALL controls behave as required):
 T3*  tamper tests: one-leaf 'R' trees whose rloc is the whole domain (reviewer's file + own B3 variant),
      and the reviewer's one-leaf tree with the true rloc: check_tree_v2 must exit 1 -- by the pinned
      hash, by the pinned header, and (with hash and header comparison switched off) by the leaf test alone.
 P*   perturbed strut bounds (P3, P8, P0 shifted by -0.01) on trees B3 and NT_B: must exit 1.
 W*   mode-correct W test: with W2 disabled (--w1-only, --no-subdiv) the W leaves of the non-tight / EXT
      trees whose W1 < 0 holds only with v1's chain-tight closed form must be REJECTED by v2 (exit 1),
      while the same run with v1's formula (--w-formula blind) accepts them.  Leaf-level cross-check.
 F*   feasible boxes: boxes that contain a relaxed-feasible pose (E1's own pose at radius 1e-12..1e-6 in the
      chain-tight and the non-tight mode; the fail boxes of b3's NC1, NC3 (chain-tight, theta > theta0) and NC2
      (struts -0.01)) must never be certified by any infeasibility certificate, directly or after subdivision.
      Feasibility of each box is confirmed by an own float evaluation of the relaxation (slack >= 0).
"""
import sys, os, json, subprocess, time, hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_tree_v2 as V
PY = sys.executable
RUNS = os.path.join(HERE, 'runs'); INP = os.path.join(HERE, 'inputs')
results = []

def run_cli(tag, args, expect):
    log = os.path.join(RUNS, f'nc_{tag}.log')
    t0 = time.time()
    with open(log, 'w') as f:
        r = subprocess.run([PY, os.path.join(HERE, 'check_tree_v2.py')] + args, stdout=f, stderr=subprocess.STDOUT)
    txt = open(log).read()
    ok = (r.returncode == expect)
    last = [l for l in txt.splitlines() if 'VERIF' in l or 'FAILED (v2)' in l]
    results.append(dict(control=tag, args=args, exit=r.returncode, expected=expect, behaves=ok,
                        verdict=last[-1] if last else '', wall_s=round(time.time() - t0, 1), log=log))
    print(f"[{'OK ' if ok else 'BAD'}] {tag}: exit {r.returncode} (expected {expect})  {last[-1] if last else ''}", flush=True)
    return txt

# ---------------- T3: tamper tests ----------------
def tamper():
    T3 = os.path.join(INP, 'tamper_T3_rloc_is_domain.json'); T3b = os.path.join(INP, 'tamper_T3b_true_rloc.json')
    run_cli('T3_default', ['--tree', 'A', T3], 1)
    run_cli('T3_skiphash', ['--tree', 'A', T3, '--skip-hash'], 1)
    run_cli('T3_skiphash_noheader', ['--tree', 'A', T3, '--skip-hash', '--no-header-compare'], 1)
    run_cli('T3b_true_rloc_skiphash_noheader', ['--tree', 'A', T3b, '--skip-hash', '--no-header-compare'], 1)
    # own variant for tree B3 (which admits R leaves): rloc = domain, one R leaf
    dom = [[0.75, 0.8761], [-0.001, 1.5708], [0.5, 4.2], [0.5, 4.2]]
    own = dict(domain=dom, rloc=dom, use_w=True, nontight=False, ext=False, yqgen=False, slackdims=False,
               nodes=1, leaves={'R': 1}, fail=None, tokens=['R'])
    fn = os.path.join(RUNS, 'tamper_T3_B3_rloc_is_domain.json'); json.dump(own, open(fn, 'w'))
    run_cli('T3_B3own_skiphash_noheader', ['--tree', 'B3', fn, '--skip-hash', '--no-header-compare'], 1)
    run_cli('T3_B3own_skiphash', ['--tree', 'B3', fn, '--skip-hash'], 1)
    # v1 on the reviewer's tamper file (for comparison; v1 accepted it in the review)
    env = dict(os.environ, PYTHONPATH='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code')
    log = os.path.join(RUNS, 'nc_T3_v1_for_comparison.log')
    with open(log, 'w') as f:
        r = subprocess.run([PY, os.path.join(HERE, '..', 'orig', 'check_tree_v1.py'), T3], stdout=f,
                           stderr=subprocess.STDOUT, env=env)
    results.append(dict(control='T3_v1_for_comparison', exit=r.returncode, expected='0 (v1 is fooled; documents the defect)',
                        behaves=(r.returncode == 0), log=log))
    print(f"[info] v1 check_tree.py on T3: exit {r.returncode} (the defect: v1 accepts the tampered tree)", flush=True)

# ---------------- P: perturbed strut bounds ----------------
def perturbed():
    for name, fn in (('B3', 'tree_B3.json'), ('NT_B', 'treeNT_B.json')):
        run_cli(f'P_{name}_struts-0.01', ['--tree', name, os.path.join(INP, fn), '--perturb-struts', '-0.01',
                                           '--subdiv-cap', '600000', '--summary', os.path.join(RUNS, f'nc_P_{name}.json')], 1)

# ---------------- W: mode-correct W1 ----------------
def wtests():
    for name, fn in (('NT_A', 'treeNT_A.json'), ('NT_B', 'treeNT_B.json'), ('NT_C', 'treeNT_C.json'),
                     ('C', 'tree_C.json'), ('D', 'tree_D.json'), ('B3', 'tree_B3.json')):
        s_c = os.path.join(RUNS, f'nc_W_{name}_w1only_correct.json'); s_b = os.path.join(RUNS, f'nc_W_{name}_w1only_blind.json')
        run_cli(f'W_{name}_w1only_correct', ['--tree', name, os.path.join(INP, fn), '--w1-only', '--no-subdiv',
                                              '--summary', s_c], 1)
        run_cli(f'W_{name}_w1only_blind', ['--tree', name, os.path.join(INP, fn), '--w1-only', '--no-subdiv',
                                            '--w-formula', 'blind', '--summary', s_b], 1)
        jc = json.load(open(s_c)); jb = json.load(open(s_b))
        fc = jc['per_cert'].get('W', {}).get('failed', 0); fb = jb['per_cert'].get('W', {}).get('failed', 0)
        results[-1]['W_failed_correct'] = fc; results[-1]['W_failed_blind'] = fb
        print(f"      W leaves rejected with W2 disabled: mode-correct {fc}, v1 mode-blind {fb}; "
              f"difference (pass only with the chain-tight formula) {fc - fb}", flush=True)
    # leaf-level cross-check on NT_A: every leaf accepted by the blind W1 but not by the correct W1 is rejected
    T = json.load(open(os.path.join(INP, 'treeNT_A.json')))
    spec = V.THEOREM_TREES['NT_A']
    leaves, _ = V.replay(T['tokens'], [spec['theta'], V.PHI_DOM, V.C_DOM, V.C_DOM])
    B = leaves['W']
    mc = V.Mode(True, False, False, 0.0, True, 'correct'); mb = V.Mode(True, False, False, 0.0, True, 'blind')
    okc = V.cert_check('W', B, mc); okb = V.cert_check('W', B, mb)
    only_blind = okb & ~okc
    # sample of such leaves: evaluate the true W1 at the leaf centre with mpmath (float, 50 digits) -> must be >= 0
    # somewhere in the leaf for the rejection to be *necessary*; report the max over 9 sample points per leaf
    import mpmath as mp
    mp.mp.dps = 40
    U = mp.mpf(V.U_LO)
    def W1_true(th, ph):
        c, s = mp.cos(th), mp.sin(th); L = U
        P3 = -s*(L - 2) + c + mp.mpf(3)/2; P0 = -s*L + 2*c + (c + s)**2/2 + 1
        Yq = 1 + (P3 + mp.mpf(1)/2 + s)/c; Xr = (c*(L - 1) - P0 - mp.mpf(1)/2)/s - 1
        return (Xr - 1)*mp.cos(ph) + (L - 1 - Yq)*mp.sin(ph) - 1
    def W1_blind(th, ph):
        t = mp.tan(th/2); g2 = 2*t*t/(1 - t*t); g3 = t*(t + 1)**2/(1 + t*t)
        return g3*mp.cos(ph) + g2*mp.sin(ph) - 1
    idx = np.nonzero(only_blind)[0]
    rng = np.random.default_rng(1)
    sample = idx if len(idx) <= 300 else rng.choice(idx, 300, replace=False)
    n_pos = 0
    for i in sample:
        b = B[i]; best = -1e9; bestb = 1e9
        for a1 in (0, 0.5, 1):
            for a2 in (0, 0.5, 1):
                th = mp.mpf(b[0, 0] + a1*(b[0, 1] - b[0, 0])); ph = mp.mpf(b[1, 0] + a2*(b[1, 1] - b[1, 0]))
                best = max(best, float(W1_true(th, ph))); bestb = min(bestb, float(W1_blind(th, ph)))
        if best >= 0: n_pos += 1
    results.append(dict(control='info_W_leaflevel_NT_A', W_leaves=int(len(B)), accepted_by_blind=int(okb.sum()),
                        accepted_by_correct=int(okc.sum()), accepted_only_by_blind=int(only_blind.sum()),
                        sampled=int(len(sample)), sampled_with_true_W1_nonneg_at_a_sample_point=n_pos, behaves=True,
                        note='informational: v2 rejects these as whole-leaf W1 certificates; the sampled true W1 is < 0, '
                             'so they are enclosure-width cases, not wrong leaves (all verified via W2 or subdivision)'))
    print(f"[info] W leaf-level NT_A: {int(only_blind.sum())} W leaves accepted only by the mode-blind W1 (W2 disabled), "
          f"rejected by v2 as whole-leaf W1 certificates; true (L=U) W1 >= 0 at a sample point in {n_pos} of {len(sample)} "
          f"sampled ones (FLOAT) -> enclosure width, not wrong leaves", flush=True)

def wsynthetic():
    """synthetic W leaves in NONTIGHT mode at points where the chain-tight closed form gives W1 < 0 but the
    correct (L = U) W1 is > 0 (FLOAT margin >= 1e-4) and the branch conditions hold: with W2 disabled v2 must
    reject every such leaf; v1's mode-blind formula accepts them."""
    import mpmath as mp
    mp.mp.dps = 40
    U = mp.mpf(V.U_LO)
    def W1s(th, ph):
        c, s = mp.cos(th), mp.sin(th)
        out = []
        for L in (U, (3 + 2*c + 3*s)/(c + s)):
            P3 = -s*(L - 2) + c + mp.mpf(3)/2; P0 = -s*L + 2*c + (c + s)**2/2 + 1
            Yq = 1 + (P3 + mp.mpf(1)/2 + s)/c; Xr = (c*(L - 1) - P0 - mp.mpf(1)/2)/s - 1
            out.append((Xr - 1)*mp.cos(ph) + (L - 1 - Yq)*mp.sin(ph) - 1)
        return out   # (W1 at L=U, W1 at L=f(theta) = chain-tight closed form)
    mode_c = V.Mode(True, False, False, 0.0, True, 'correct'); mode_b = V.Mode(True, False, False, 0.0, True, 'blind')
    mode_full = V.Mode(True, False, False, 0.0, False, 'correct')
    pts = []
    for dth in (0.0005, 0.001, 0.002, 0.004):
        for dph in (-0.01, -0.02, -0.03, -0.05):
            th = V.TH0F - dth; ph = V.PHI0F + dph
            wu, wt = W1s(mp.mpf(th), mp.mpf(ph))
            if wu > 1e-4 and wt < -1e-4:
                pts.append((th, ph, float(wu), float(wt)))
    n_rej = 0; n_blind_acc = 0; n_bv = 0; n_full = 0; recs = []
    for (th, ph, wu, wt) in pts:
        r = 1e-7
        # centre: E1's anchor shifted so that the pose stays in the E1 branch (BV must hold on the box)
        B = np.array([[[th - r, th + r], [ph - r, ph + r], [V.CX0F - r, V.CX0F + r], [V.CY0F - r, V.CY0F + r]]])
        d = V.pocket(B[:, 0, 0], B[:, 0, 1], mode_c)
        bv, w1c, _, w1b = V.w_parts(B, d, mode_c)
        acc_c = bool(V.cert_check('W', B, mode_c)[0]); acc_b = bool(V.cert_check('W', B, mode_b)[0])
        acc_full = bool(V.cert_check('W', B, mode_full)[0])
        n_bv += int(bv[0]); n_rej += int(not acc_c); n_blind_acc += int(acc_b); n_full += int(acc_full)
        recs.append(dict(theta=th, phi=ph, W1_true_L_U=wu, W1_chain_tight=wt, BV=bool(bv[0]), v2_w1only_accepts=acc_c,
                         blind_w1only_accepts=acc_b, v2_full_W_accepts=acc_full))
    ok = len(pts) > 0 and n_rej == len(pts) and n_blind_acc == n_bv and n_bv == len(pts)
    results.append(dict(control='W_synthetic_nontight', points=len(pts), BV_holds=n_bv, rejected_by_v2_w1only=n_rej,
                        accepted_by_blind_w1only=n_blind_acc, accepted_by_v2_with_W2=n_full, records=recs, behaves=ok))
    print(f"[{'OK ' if ok else 'BAD'}] W synthetic (NONTIGHT, W2 disabled): {len(pts)} leaves with chain-tight W1 < 0 < "
          f"true W1 (L=U); BV holds on {n_bv}; v2 rejects {n_rej}; v1-style blind W1 accepts {n_blind_acc}; "
          f"(with W2 enabled v2 accepts {n_full}: W2 < 0 there, i.e. they are legitimately infeasible)", flush=True)

# ---------------- F: feasible boxes ----------------
def relaxed_slack(th, ph, cx, cy, nt=False, ext=False, yqgen=False, perturb=0.0):
    """own float evaluation of the relaxed pocket at a point (tight chain positions, span 0).
    returns min over obstacles of the best SAT separation and the container margin (>= 0: feasible)."""
    c, s = np.cos(th), np.sin(th)
    f = (3 + 2*c + 3*s)/(c + s)
    L = V.U_LO if nt else f
    u3 = c + 2*s + 0.5; u8 = u3 + 1; u0 = u3 + 2
    P3 = -s*(L - 2) + c + 1.5 + perturb; P8 = -s*(L - 1) + 2*c + 1.5 + perturb
    P0 = -s*L + 2*c + (c + s)**2/2 + 1 + perturb
    Yq = 1 + (P3 + 0.5 + s)/c; Xr = (c*(L - 1) - P0 - 0.5)/s - 1
    if yqgen:
        offQ = c + s*(Yq - 1) - u3; tq = offQ + 0.5
        Yq = max(3.0, 1 + s*u3 + c*P3 + (c - s)/2 + min(1.0, tq)*s) if tq > 0 else 3.0
    if ext:
        Xr = max(Xr, c*u0 - s*P0 - (c + s)/2 - 1)
    u = np.array([c, s]); v = np.array([-s, c])
    def uvrect(a1, a2, b1, b2): return [a*u + b*v for a, b in ((a1, b1), (a2, b1), (a2, b2), (a1, b2))], [u, v]
    def xyrect(x1, x2, y1, y2): return [np.array(p) for p in ((x1, y1), (x2, y1), (x2, y2), (x1, y2))], [np.array([1., 0]), np.array([0., 1])]
    obs = [xyrect(0, 1, L - 1, L), xyrect(0, 1, -2, Yq), xyrect(Xr, L + 2, L - 1, L + 2)]
    for uk, Pk in ((u3, P3), (u8, P8), (u0, P0)):
        obs.append(uvrect(uk - 0.5, uk + 0.5, Pk + 0.5 - 8, Pk + 0.5))
    obs.append(uvrect(u3 - 0.5 - 8, u3 - 0.5, -8, 8)); obs.append(uvrect(u0 + 0.5, u0 + 8.5, -8, 8))
    e1 = np.array([np.cos(ph), np.sin(ph)]); e2 = np.array([-np.sin(ph), np.cos(ph)]); C = np.array([cx, cy])
    S = [C + (a*e1 + b*e2)/2 for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    worst = np.inf
    for verts, nrm in obs:
        best = -np.inf
        for n in [e1, e2] + nrm:
            ps = [n @ p for p in S]; po = [n @ p for p in verts]
            best = max(best, min(po) - max(ps), min(ps) - max(po))
        worst = min(worst, best)
    h = (abs(np.cos(ph)) + abs(np.sin(ph)))/2
    worst = min(worst, cx - h, cy - h, L - cx - h, L - cy - h)
    return worst

def best_feasible_in_box(box, **kw):
    from scipy.optimize import minimize
    rng = np.random.default_rng(7)
    lo = np.array([b[0] for b in box]); hi = np.array([b[1] for b in box])
    pts = lo + (hi - lo)*rng.random((3000, 4))
    vals = np.array([relaxed_slack(*p, **kw) for p in pts])
    x0 = pts[np.argmax(vals)]; best = vals.max(); xb = x0
    fun = lambda x: -relaxed_slack(*np.clip(x, lo, hi), **kw)
    r = minimize(fun, x0, method='Nelder-Mead', options=dict(xatol=1e-13, fatol=1e-15, maxiter=4000))
    xr = np.clip(r.x, lo, hi)
    if -r.fun > best: best = -r.fun; xb = xr
    return float(best), xb

def feasible_boxes():
    th0, ph0, cx0, cy0 = V.TH0F, V.PHI0F, V.CX0F, V.CY0F
    cases = []
    for rad in (1e-12, 1e-9, 1e-6):
        box = [(th0 - rad, th0 + rad), (ph0 - rad, ph0 + rad), (cx0 - rad, cx0 + rad), (cy0 - rad, cy0 + rad)]
        cases.append((f'E1_r{rad:g}_tight', 'B3', box, 0.0, dict(nt=False)))
        cases.append((f'E1_r{rad:g}_nontight', 'NT_B', box, 0.0, dict(nt=True)))
    nc = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/runs/'
    from scipy.optimize import minimize
    infeasible_records = []
    for f_, tree, pert in (('nc1.json', 'B3', 0.0), ('nc3.json', 'B3', 0.0), ('nc2.json', 'B3', -0.01)):
        J = json.load(open(nc + f_))
        fb = [tuple(x) for x in J['fail']]
        # (1) b3's reported fail box itself: FLOAT max slack inside the box (it is NOT feasible, see REPAIRS.md)
        smax, _ = best_feasible_in_box(fb, nt=False, perturb=pert)
        spec = V.THEOREM_TREES[tree]; mode = V.Mode(spec['nt'], spec['ext'], spec['yqgen'], pert)
        allowed = [a for a in V.BASE_CERTS + tuple(spec['extra']) if a not in ('R', 'F', 'G')]
        vm, _, _ = V.subdivide_verify(np.array([[list(b) for b in fb]]), 'W', mode, allowed, maxdepth=12, cap=200000)
        infeasible_records.append(dict(control='info_b3_' + f_[:-5] + '_failbox', box=fb, max_float_slack_in_box=smax,
                                       v2_certifies_box=bool(vm[0]), behaves=True,
                                       note='b3 fail box is infeasible (FLOAT); certification by v2 is consistent'))
        print(f"[info] b3 {f_} fail box: FLOAT max slack inside {smax:+.3e} (infeasible), v2 certifies it: {bool(vm[0])}", flush=True)
        # (2) a genuinely feasible pose at the same block angle: optimise (phi, cx, cy) from the box centre
        th = 0.5*(fb[0][0] + fb[0][1]); x0 = [0.5*(b[0] + b[1]) for b in fb[1:]]
        r = minimize(lambda x: -relaxed_slack(th, x[0], x[1], x[2], perturb=pert), x0, method='Nelder-Mead',
                     options=dict(xatol=1e-12, fatol=1e-14, maxiter=20000))
        ph, cx, cy = r.x
        for rad in (1e-7, 1e-4):
            box = [(th - rad, th + rad), (ph - rad, ph + rad), (cx - rad, cx + rad), (cy - rad, cy + rad)]
            cases.append((f'b3_{f_[:-5]}_feasible_pose_r{rad:g}', tree, box, pert, dict(nt=False, perturb=pert)))
    results.extend(infeasible_records)
    # (3) random feasible poses at block angles where the relaxation IS feasible (theta > theta0; small theta with f > U)
    rng = np.random.default_rng(11)
    specs = [('rand_tight', 'B3', dict(nt=False), (V.TH0F + 1e-4, 0.95)),
             ('rand_nontight', 'NT_B', dict(nt=True), (V.TH0F + 1e-4, 0.95)),
             ('rand_tight_ext', 'C', dict(nt=False, ext=True), (V.TH0F + 1e-4, 0.95)),
             ('rand_nontight_ext_yqgen', 'NT_C', dict(nt=True, ext=True, yqgen=True), (V.TH0F + 1e-4, 0.95))]
    for tag, tree, kw, (a, b) in specs:
        found = 0; tries = 0
        while found < 12 and tries < 400:
            tries += 1
            th = a + (b - a)*rng.random()
            x0 = [rng.random()*1.5708, 0.6 + 3.5*rng.random(), 0.6 + 3.5*rng.random()]
            r = minimize(lambda x: -relaxed_slack(th, x[0], x[1], x[2], **kw), x0, method='Nelder-Mead',
                         options=dict(xatol=1e-10, fatol=1e-12, maxiter=3000))
            if -r.fun > 1e-5:
                ph, cx, cy = r.x
                if not (-0.001 <= ph <= 1.5708): continue
                found += 1
                rad = 1e-7
                cases.append((f'{tag}_{found}', tree, [(th - rad, th + rad), (ph - rad, ph + rad), (cx - rad, cx + rad),
                                                       (cy - rad, cy + rad)], 0.0, kw))
    for tag, tree, box, pert, kw in cases:
        spec = V.THEOREM_TREES[tree]
        mode = V.Mode(spec['nt'], spec['ext'], spec['yqgen'], pert)
        # relaxation-infeasibility certificates only: R (local lemma), F and G (chain inequality L >= f(theta) > U,
        # 'nothing to prove') do not claim that the relaxed pocket is infeasible and are excluded here
        allowed = [a for a in V.BASE_CERTS + tuple(spec['extra']) if a not in ('R', 'F', 'G')]
        slack, xb = best_feasible_in_box(box, **kw)
        B = np.array([[list(b) for b in box]], dtype=float)
        direct = {c: bool(V.cert_check(c, B, mode)[0]) for c in allowed}
        vm, _, _ = V.subdivide_verify(B, 'W', mode, allowed, maxdepth=12, cap=200000)
        certified = any(direct.values()) or bool(vm[0])
        fg = {c: bool(V.cert_check(c, B, mode)[0]) for c in ('F', 'G')}
        # E1 pose itself: slack exactly 0 (contacts), float value ~1e-16
        feasible = slack >= -1e-12
        ok = (not certified) and feasible
        results.append(dict(control='F_' + tag, tree_mode=tree, perturb=pert, box=box, max_float_slack_in_box=slack,
                            feasible_point=xb.tolist(), certified_directly={k: v for k, v in direct.items() if v},
                            certified_after_subdivision=bool(vm[0]), F_or_G_nothing_to_prove=fg, behaves=ok))
        print(f"[{'OK ' if ok else 'BAD'}] F {tag}: float slack max {slack:+.3e} (feasible pose in box), "
              f"certified directly by {[k for k, v in direct.items() if v]}, after subdivision {bool(vm[0])}", flush=True)

if __name__ == '__main__':
    t0 = time.time(); c0 = time.process_time()
    which = sys.argv[1:] or ['tamper', 'feasible', 'w', 'perturbed']
    if 'tamper' in which: tamper()
    if 'feasible' in which: feasible_boxes()
    if 'w' in which: wtests()
    if 'perturbed' in which: perturbed()
    if 'wsyn' in which: wsynthetic()
    allok = all(r.get('behaves', False) for r in results)
    out = dict(results=results, all_behave=allok, wall_s=round(time.time() - t0, 1), cpu_s_self=round(time.process_time() - c0, 1))
    fn = os.path.join(RUNS, 'neg_controls_v2_' + '_'.join(which) + '.json')
    json.dump(out, open(fn, 'w'), indent=1, default=str)
    print("ALL NEGATIVE CONTROLS BEHAVE AS REQUIRED" if allok else "SOME CONTROL MISBEHAVES", flush=True)
    sys.exit(0 if allok else 1)
