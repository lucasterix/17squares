"""
S2.3 live Knuth estimates (FLOAT; never a bound).  One config = (profile, L, variant, N, R).

For every repeat r (seed from SeedSequence, estimator.batch_seeds(base_seed, R)): N independent Knuth dives
(uniform child) on the live Engine23; single-dive value X = 1 + d1 + d1 d2 + ... ; estimate = mean of the N values.
Stored raw per config (raw/<cfg>.npz): X (R x N), dive length, end outcome, and the branching factors d_k
(int16, padded with -1) so that depth profiles and subtree predictions can be recomputed later.

Reported per repeat: estimate, sample relvar (var/mean^2, ddof=1), relvar/N, max single-dive share, CPU.
Across repeats: mean, min, max, max/min, Markov lower bound min_r/2 (holds with prob >= 1 - 2^-R; Lemma 2b of
S2.1's s2_engine_lemmas.tex), regime flags (task: relvar/N < 0.1 'typical', else 'lower-biased indication';
S2.1's calibrated Go regime: every repeat max share <= 0.10 and relvar/N <= 0.03, max/min <= 3).
ALERT: any dive that ends in a PACKING leaf is re-checked by S2.1's verify_packing (separate SAT code path); a
verified packing with side < U - 1e-9 triggers the ALERT file (rule 8) and stops the run.
"""
import os, sys, json, time, math, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine import Profile, verify_packing, OUT_NAMES, OUT_PACKING, OUT_CLOSED_VARIANT
from engine23 import Engine23
from estimator import batch_seeds

BASE = os.path.dirname(HERE)
U = 4.675530093604550951634
ALERT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/ALERT_CANDIDATE_BELOW_U.md'


def cfg_name(c):
    s = '%s_L%s_%s' % (c['profile'], c['Ltag'], c['variant'])
    if c.get('tag'):
        s += '_' + c['tag']
    return s


def seed_of(name):
    return int(hashlib.sha256(name.encode()).hexdigest()[:8], 16)


def build_engine(c, profs):
    """returns (engine, description of closers)"""
    from closures23 import make_closers, chain_spec_for
    p = profs[c['profile']]
    prof = Profile(p['angles_deg'], c['L'], c['profile'])
    v = c['variant']
    if v == 'comb':
        v = {'E1': 'bcde', 'Burns': 'bde'}.get(c['profile'], 'de')
    branch = 'chainfirst_viol' if 'e' in v else 'failfirst_viol'
    cs = chain_spec_for(c['profile'], profs, prof) if branch == 'chainfirst_viol' else None
    eng = Engine23(prof, branch=branch, chain_spec=cs)
    desc = make_closers(eng, c, profs)
    return eng, desc, cs


def alert(c, xv, ov, cont):
    with open(ALERT, 'w') as f:
        f.write('# ALERT candidate below U (p2-s23-estimates)\n\n')
        f.write('config: %s\nL = %.15f (U - L = %.3e)\nverify_packing: overlap %.3e, container %.3e\n' %
                (json.dumps(c), c['L'], U - c['L'], ov, cont))
        f.write('centres x: %s\ncentres y: %s\n' % (list(map(float, xv[:len(xv) // 2])), list(map(float, xv[len(xv) // 2:]))))
        f.write('verified by: S2.1 verify_packing (vertex SAT, all 8 normals), float.\n')


def run(c, profs, outdir, rawdir, log=print):
    name = cfg_name(c)
    N, R = int(c['N']), int(c['R'])
    eng, desc, cs = build_engine(c, profs)
    seeds = batch_seeds(seed_of(name), R)
    X = np.zeros((R, N)); dlen = np.zeros((R, N), dtype=np.int16); outc = np.zeros((R, N), dtype=np.int8)
    DMAX = 80
    dks = np.full((R, N, DMAX), -1, dtype=np.int16)
    reps = []
    t_all = time.process_time()
    lp_total = 0
    nodes_total = 0
    closed_var = 0
    packings = 0
    for r, sd in enumerate(seeds):
        rng = np.random.default_rng(sd)
        t0 = time.process_time(); w0 = time.perf_counter()
        for t in range(N):
            ds, faces, out, lp = eng.dive_path(rng)
            lp_total += lp
            nodes_total += len(ds)
            prod = 1.0; x = 1.0
            for d in ds:
                prod *= d
                x += prod
            X[r, t] = x
            dlen[r, t] = len(ds)
            outc[r, t] = out
            m = min(len(ds), DMAX)
            dks[r, t, :m] = ds[:m]
            if out == OUT_CLOSED_VARIANT:
                closed_var += 1
            if out == OUT_PACKING:
                packings += 1
                xv = eng.last_packing
                pr2 = Profile(eng.p.angles_deg, eng.p.L + 1e-12, 'chk')
                ov, cont = verify_packing(pr2, xv)
                log('!! PACKING leaf in %s repeat %d dive %d: overlap %.3e container %.3e' % (name, r, t, ov, cont))
                if ov <= 1e-9 and cont <= 1e-9 and c['L'] < U - 1e-9:
                    alert(c, xv, ov, cont)
                    raise SystemExit('ALERT written')
        cpu = time.process_time() - t0
        x = X[r]
        m = x.mean()
        rv = x.var(ddof=1) / (m * m) if m > 0 else float('nan')
        reps.append(dict(repeat=r, seed=int(sd), estimate=float(m), sample_relvar=float(rv), relvar_over_N=float(rv / N),
                         max_share=float(x.max() / x.sum()), cpu_s=float(cpu), wall_s=float(time.perf_counter() - w0),
                         mean_dive_len=float(dlen[r].mean()), max_dive_len=int(dlen[r].max())))
        log('  %s r=%d est=%.4g relvar/N=%.3g share=%.3f cpu=%.0fs len=%.1f' %
            (name, r, m, rv / N, reps[-1]['max_share'], cpu, dlen[r].mean()))
    cpu_all = time.process_time() - t_all
    ests = np.array([q['estimate'] for q in reps])
    typical = all(q['relvar_over_N'] < 0.1 for q in reps)
    s21_go = (all(q['max_share'] <= 0.10 and q['relvar_over_N'] <= 0.03 for q in reps)
              and (ests.max() / ests.min() <= 3 if ests.min() > 0 else False))
    ends = {OUT_NAMES[k]: int(np.sum(outc == k)) for k in range(len(OUT_NAMES))}
    pooled = X.reshape(-1)
    pm = pooled.mean()
    summ = dict(config=c, name=name, variant_desc=desc, chain_spec=cs, N=N, R=R, repeats=reps,
                est_mean=float(ests.mean()), est_min=float(ests.min()), est_max=float(ests.max()),
                max_over_min=float(ests.max() / ests.min()) if ests.min() > 0 else None,
                pooled_estimate=float(pm), pooled_relvar=float(pooled.var(ddof=1) / pm ** 2),
                pooled_relvar_over_NR=float(pooled.var(ddof=1) / pm ** 2 / (N * R)),
                markov_lower_bound_k2=float(ests.min() / 2), markov_conf=1 - 2.0 ** (-R),
                regime_typical_relvarN_lt_0p1=bool(typical), regime_s21_go=bool(s21_go),
                end_outcomes=ends, closed_variant_dives=closed_var, packing_leaves=packings,
                nodes_on_paths=int(nodes_total), lp_solves=int(lp_total),
                ms_per_node_cpu=1e3 * cpu_all / max(nodes_total, 1), ms_per_dive_cpu=1e3 * cpu_all / (N * R),
                cpu_s=float(cpu_all), finished=time.strftime('%Y-%m-%d %H:%M:%S'))
    # depth profile (Knuth estimate of #nodes at depth k, pooled)
    prof_d = []
    P = np.ones(R * N)
    D = dks.reshape(R * N, DMAX).astype(np.float64)
    for k in range(DMAX):
        dk = D[:, k]
        prof_d.append(float(P.mean()))
        P = P * np.where(dk < 0, 0.0, dk)
        if not np.any(P > 0):
            break
    summ['depth_profile_knuth'] = prof_d
    np.savez_compressed(os.path.join(rawdir, name + '.npz'), X=X, dlen=dlen, outc=outc, dks=dks)
    with open(os.path.join(outdir, name + '.json'), 'w') as f:
        json.dump(summ, f, indent=1)
    log('DONE %s mean=%.4g [%.4g, %.4g] markov>=%.3g typical=%s s21go=%s cpu=%.0fs ms/node=%.3f' %
        (name, summ['est_mean'], summ['est_min'], summ['est_max'], summ['markov_lower_bound_k2'], typical, s21_go,
         cpu_all, summ['ms_per_node_cpu']))
    return summ
