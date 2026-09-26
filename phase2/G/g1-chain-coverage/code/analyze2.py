"""final aggregation for g1-chain-coverage (FLOAT).  -> runs/final_summary.json and printed tables."""
import sys, json, glob
import numpy as np
U = 4.675530093604550951634
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
EDGES = [0, 1e-4, 1e-3, 2e-3, 5e-3, 1e-2, 2e-2, 5e-2, 1e-1]
E1TOL = 1e-9          # L - U below this: E1 itself (c = U exactly; excluded from coverage fractions)


def load(fn):
    d = np.load(fn)
    D = d['data']; cols = list(d['cols'])
    out = {c: D[:, i] for i, c in enumerate(cols)}
    out['graph'] = d['graph']; out['groups'] = d['groups']
    return out


def merge_paths():
    parts = [load(f) for f in sorted(glob.glob(DIR + '/runs/paths_part[0-9].npz'))]
    keys = set().union(*[set(p) for p in parts])
    for p in parts:
        for k in keys:
            if k not in p:
                p[k] = np.full(len(p['idx']), np.nan)
    S = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    for k in ('c_robx', 'c_robg'):
        if k not in S:
            S[k] = np.full(len(S['idx']), np.nan)
    S['b1_version'] = 'paths: v2 random sample (runs/paths_b1v2_sample.npz); part-1 v1 values ignored'
    # supplement: robx/robg for a random subsample of part 1
    try:
        sp = np.load(DIR + '/runs/paths_supp_part1.npz')
        pos = {int(i): k for k, i in enumerate(S['idx'])}
        for i, cx, cg in sp['data']:
            k = pos.get(int(i))
            if k is not None:
                S['c_robx'][k] = cx; S['c_robg'][k] = cg
    except FileNotFoundError:
        pass
    # de-duplicate (a record processed twice keeps its first row)
    _, first = np.unique(S['idx'].astype(int), return_index=True)
    keep = np.sort(first)
    return {k: (v[keep] if isinstance(v, np.ndarray) and len(v) == len(S['idx']) else v) for k, v in S.items()}


def binstats(L, c):
    s = L - c
    rows = []
    for a, b in zip(EDGES[:-1], EDGES[1:]):
        m = (L - U >= a) & (L - U < b) & (L - U >= E1TOL) & np.isfinite(c)
        if m.sum() == 0:
            rows.append(dict(bin='[%g,%g)' % (a, b), n=0)); continue
        rows.append(dict(bin='[%g,%g)' % (a, b), n=int(m.sum()), slack_q10=float(np.quantile(s[m], .1)), slack_med=float(np.median(s[m])),
                         slack_q90=float(np.quantile(s[m], .9)), slack_max=float(s[m].max()),
                         cU_q10=float(np.quantile(c[m] - U, .1)), cU_med=float(np.median(c[m] - U)), cU_min=float((c[m] - U).min()),
                         frac_c_gt_U=float((c[m] > U).mean())))
    return rows


def cov(L, c, eps, extra=None):
    m = (L - U <= eps) & (L - U >= E1TOL) & np.isfinite(c)
    if extra is not None:
        m &= extra
    return dict(n=int(m.sum()), frac=float((c[m] > U).mean()) if m.sum() else None)


def cov_weighted(Ls, cs, Lpop, eps, strata):
    """stratified estimate: within each stratum of L-U the evaluated records are a uniform random subset
    (part 1 = complete lowest stratum; part 2 = random-order prefix).  Returns weighted fraction and details."""
    num = 0.0; den = 0; rows = []
    for a, b in zip(strata[:-1], strata[1:]):
        if a >= eps:
            break
        bb = min(b, eps)
        Np = int(((Lpop - U >= max(a, E1TOL)) & (Lpop - U < bb)).sum())
        m = (Ls - U >= max(a, E1TOL)) & (Ls - U < bb) & np.isfinite(cs)
        if Np == 0:
            continue
        fr = float((cs[m] > U).mean()) if m.sum() else None
        rows.append(dict(stratum='[%g,%g)' % (a, bb), N_pop=Np, n_eval=int(m.sum()), frac=fr))
        if fr is not None:
            num += Np * fr; den += Np
    return dict(frac_weighted=num / den if den else None, pop_covered=den, strata=rows)


def main():
    rep = {}
    S = merge_paths()
    idx = S['idx'].astype(int)
    lab = np.load(DIR + '/data/path_labels.npz')
    dist = np.load(DIR + '/data/dist_e1.npz')
    dE = dist['paths_e1'][idx]
    Lpol = lab['Lpol'][idx]
    B = load(DIR + '/runs/basins.npz'); C = load(DIR + '/runs/catalogue.npz')
    dEb = dist['bas_e1'][B['idx'].astype(int)]; dEc = dist['cat_e1'][C['idx'].astype(int)]
    rep['n'] = dict(paths=int(len(idx)), paths_total=113592, basins=int(len(B['L'])), catalogue=int(len(C['L'])), b1_version=S['b1_version'])
    rep['validity'] = {nm: {g: dict(min_slack=float(np.nanmin(X['L'] - X['c_' + g])), n_c_gt_L=int(np.nansum((X['L'] - X['c_' + g]) < -1e-9)))
                            for g in ('full', 'rob', 'b1', 'robx', 'robg') if ('c_' + g) in X} for nm, X in (('paths', S), ('basins', B), ('catalogue', C))}
    rep['minsep'] = dict(paths=float(S['minsep'].min()), basins=float(B['minsep'].min()), catalogue=float(C['minsep'].min()))
    rep['e1_copies'] = dict(catalogue=int((C['L'] - U < E1TOL).sum()), basins=int((B['L'] - U < E1TOL).sum()), paths=int((S['L'] - U < E1TOL).sum()))
    # b1 on paths: the v2 random sample (v1 values of part 1 are an admission-tolerance artefact)
    try:
        bs = np.load(DIR + '/runs/paths_b1v2_sample.npz')
        Lb1, cb1 = bs['data'][:, 1], bs['data'][:, 2]
        rep['n']['paths_b1v2_sample'] = int(len(Lb1))
    except FileNotFoundError:
        ok = np.isfinite(S['c_b1']); Lb1, cb1 = S['L'][ok], S['c_b1'][ok]
    for g in ('full', 'rob', 'robx', 'robg', 'b1'):
        if g in ('robx', 'robg') and (('c_' + g) not in B or ('c_' + g) not in C):
            continue
        Lp, cp = (Lb1, cb1) if g == 'b1' else (S['L'], S['c_' + g])
        if g in ('robx', 'robg'):
            okx = np.isfinite(cp); Lp, cp = Lp[okx], cp[okx]
        rep['bins_' + g] = dict(paths=binstats(Lp, cp), catalogue=binstats(C['L'], C['c_' + g]), basins=binstats(B['L'], B['c_' + g]))
        for eps in (0.02, 0.05):
            if g == 'b1':
                rep['cov_%s_%g' % (g, eps)] = dict(paths_sample=cov(Lp, cp, eps), catalogue=cov(C['L'], C['c_' + g], eps), basins=cov(B['L'], B['c_' + g], eps))
                continue
            if g in ('robx', 'robg'):
                rep['cov_%s_%g' % (g, eps)] = dict(paths=cov(Lp, cp, eps), catalogue=cov(C['L'], C['c_' + g], eps), basins=cov(B['L'], B['c_' + g], eps))
                continue
            rep['cov_%s_%g' % (g, eps)] = dict(paths=cov(S['L'], S['c_' + g], eps), catalogue=cov(C['L'], C['c_' + g], eps),
                                               basins=cov(B['L'], B['c_' + g], eps),
                                               paths_outside_LOCAL_E1=cov(S['L'], S['c_' + g], eps, dE > 0.01),
                                               paths_outside_SEMI_E1=cov(S['L'], S['c_' + g], eps, dE > 0.03),
                                               catalogue_outside_LOCAL_E1=cov(C['L'], C['c_' + g], eps, dEc > 0.01))
    # chain-deficient sets
    for g in ('full', 'rob', 'robg'):
        if ('c_' + g) not in B:
            continue
        for nm, X, dd, lp in (('paths', S, dE, Lpol), ('catalogue', C, dEc, None), ('basins', B, dEb, None)):
            m = (X['L'] - U <= 0.1) & (X['L'] - U >= E1TOL) & (X['c_' + g] <= U)
            res = dict(n=int(m.sum()), n_in_LOCAL_E1=int((m & (dd <= 0.01)).sum()), n_in_SEMI_E1_shell=int((m & (dd > 0.01) & (dd <= 0.03)).sum()),
                       n_outside=int((m & (dd > 0.03)).sum()))
            if m.sum():
                mo = m & (dd > 0.03)
                res['L_minus_U'] = [float((X['L'][m] - U).min()), float(np.median(X['L'][m] - U)), float((X['L'][m] - U).max())]
                for key, mm in (('all', m), ('outside_SEMI', mo)):
                    if mm.sum() == 0:
                        continue
                    blk = np.round(X['block'][mm], 1)
                    v, n = np.unique(np.where(np.isfinite(blk), blk, -1), return_counts=True)
                    o = np.argsort(-n)[:8]
                    res['block_' + key] = [(float(v[i]), int(n[i])) for i in o]
                    v, n = np.unique(X['n_axis'][mm], return_counts=True)
                    res['n_axis_' + key] = {int(a): int(b) for a, b in zip(v, n)}
                    v, n = np.unique(X['groups'][mm], return_counts=True)
                    o = np.argsort(-n)[:6]
                    res['profiles_' + key] = [(str(v[i]), int(n[i])) for i in o]
                    v, n = np.unique(X['graph'][mm], return_counts=True)
                    o = np.argsort(-n)[:6]
                    res['graphs_' + key] = [(str(v[i]), int(n[i])) for i in o]
                    if lp is not None:
                        v, n = np.unique(np.round(lp[mm], 5), return_counts=True)
                        o = np.argsort(-n)[:8]
                        res['endpoints_' + key] = [(float(v[i]), int(n[i])) for i in o]
                    res['L_' + key] = [float(x) for x in np.sort(np.unique(np.round(X['L'][mm], 6)))[:25]]
            rep['deficient_%s_%s' % (g, nm)] = res
    # stratified (population-weighted) coverage for the path records
    Lpop = np.load(DIR + '/data/paths.npz')['Lsq']
    p1 = np.load(DIR + '/runs/paths_part1.npz'); c1 = list(p1['cols'])
    cut1 = float(p1['data'][:, c1.index('L')].max() - U) + 1e-12
    strata = [0.0, cut1, 1e-4, 1e-3, 2e-3, 5e-3, 1e-2, 2e-2, 0.03]
    for g in ('full', 'rob', 'robg', 'robx'):
        if ('c_' + g) in S:
            rep['covw_%s' % g] = {('%g' % eps): cov_weighted(S['L'], S['c_' + g], Lpop, eps, strata) for eps in (0.02, 0.05)}
    # SEMI-E1 shell (0.01 < delta_E1 <= 0.03) and LOCAL-E1 ball: pointwise coverage per grammar (raw, sampled records)
    rep['cov_by_deltaE1'] = {}
    for nm_, msk in (('LOCAL (delta<=0.01)', dE <= 0.01), ('SEMI shell (0.01<delta<=0.03)', (dE > 0.01) & (dE <= 0.03)),
                     ('0.03<delta<=0.1', (dE > 0.03) & (dE <= 0.1)), ('delta>0.1', dE > 0.1)):
        row = {}
        for g in ('full', 'rob', 'robg', 'robx'):
            cc = S['c_' + g]; mm = msk & np.isfinite(cc) & (S['L'] - U >= E1TOL)
            row[g] = [float((cc[mm] > U).mean()) if mm.sum() else None, int(mm.sum())]
        rep['cov_by_deltaE1'][nm_] = row
    # transit region: path records outside SEMI-E1 (delta_E1 > 0.03) that the SAT chain does not close
    st = (S['L'] - U >= 0.005) & np.isfinite(S['c_rob'])
    tdef = st & (S['c_rob'] <= U) & (dE > 0.03)
    rep['transit'] = dict(n_stratum=int(st.sum()), n_rob_def_outside_SEMI=int(tdef.sum()),
                          frac_rob_def_stratum='%.3f' % (tdef.sum() / max(st.sum(), 1)),
                          L_minus_U=[float((S['L'][tdef] - U).min()), float((S['L'][tdef] - U).max())] if tdef.sum() else None,
                          robg_fails=int((tdef & (S['c_robg'] <= U)).sum()), robx_fails=int((tdef & (S['c_robx'] <= U)).sum()),
                          endpoint_E1=int((tdef & (np.abs(Lpol - U) < 1e-5)).sum()),
                          stratum_frac=dict(rob=float((S['c_rob'][st] > U).mean()) if st.sum() else None,
                                            robg=float(np.nanmean(np.where(np.isfinite(S['c_robg'][st]), S['c_robg'][st] > U, np.nan))) if st.sum() else None,
                                            robx=float(np.nanmean(np.where(np.isfinite(S['c_robx'][st]), S['c_robx'][st] > U, np.nan))) if st.sum() else None),
                          examples=[int(i) for i in S['idx'][tdef][:12]])
    # per chain (paths): fraction of chains whose records with L <= U+0.02 all have c > U
    d = np.load(DIR + '/data/paths.npz')
    key = d['fidx'][idx].astype(np.int64) * 10**8 + d['seed'][idx].astype(np.int64)
    for g in ('full', 'rob'):
        ok = {}
        for k, L, c, de in zip(key, S['L'], S['c_' + g], dE):
            if U + E1TOL <= L <= U + 0.02 and de > 0.01 and np.isfinite(c):
                ok.setdefault(k, []).append(c > U)
        rep['per_chain_outside_LOCAL_' + g] = dict(nchains=len(ok), frac_all_gt=float(np.mean([all(v) for v in ok.values()])) if ok else None)
    # box radii
    try:
        bx = np.load(DIR + '/runs/box.npz'); D = bx['data']; cols = list(bx['cols']); gb = lambda n: D[:, cols.index(n)]
        m = ~np.isnan(gb('r_cont'))
        ratio = gb('r_cont')[m] / np.maximum(gb('r_triv')[m], 1e-15)
        rep['box_absolute'] = dict(n=int(m.sum()), r_cont_q=[float(x) for x in np.quantile(gb('r_cont')[m], [.1, .5, .9])],
                                   r_triv_q=[float(x) for x in np.quantile(gb('r_triv')[m], [.1, .5, .9])],
                                   ratio_q=[float(x) for x in np.quantile(ratio[gb('r_triv')[m] > 0], [0, .1, .5, .9, 1])],
                                   r_cont_over_LminusU_med=float(np.median(gb('r_cont')[m] / np.maximum(gb('L')[m] - U, 1e-15))))
        for nm, sv in (('basins', 0), ('paths', 2)):
            mm = gb('src') == sv
            closable = mm & (gb('F0') > U)
            rt = gb('r_type')[closable]
            rep['box_type_' + nm] = dict(n=int(mm.sum()), n_F0_gt_U=int(closable.sum()),
                                         r_type_q=[float(x) for x in np.quantile(rt, [.1, .25, .5, .75, .9])] if len(rt) else None,
                                         frac_at_cap=float((rt >= 0.19).mean()) if len(rt) else None,
                                         median_including_zero=float(np.median(np.where(gb('F0')[mm] > U, gb('r_type')[mm], 0.0))))
            # L bins for paths
            if nm == 'paths':
                rows = []
                for a, b in zip(EDGES[:-1], EDGES[1:]):
                    mb = mm & (gb('L') - U >= a) & (gb('L') - U < b)
                    if mb.sum():
                        rr = np.where(gb('F0')[mb] > U, gb('r_type')[mb], 0.0)
                        rows.append(dict(bin='[%g,%g)' % (a, b), n=int(mb.sum()), frac_F0_gt_U=float((gb('F0')[mb] > U).mean()),
                                         r_type_med=float(np.median(rr)), r_type_q90=float(np.quantile(rr, .9)),
                                         r_cont_med=float(np.nanmedian(gb('r_cont')[mb])) if np.any(~np.isnan(gb('r_cont')[mb])) else None))
                rep['box_type_paths_bins'] = rows
        rt_all = np.where(gb('F0') > U, gb('r_type'), 0.0)
        rep['box_type_all'] = dict(n=int(len(rt_all)), median=float(np.median(rt_all)), q25=float(np.quantile(rt_all, .25)), q75=float(np.quantile(rt_all, .75)))
    except FileNotFoundError:
        pass
    try:
        fb = json.load(open(DIR + '/runs/forcing_basins.json'))
        mc = np.array([o['m_cert'] for o in fb if o['c_rob'] > U and o['L'] - U <= 0.05 and o['L'] - U >= E1TOL])
        rep['forcing_basins'] = dict(n=int(len(mc)), m_cert_q=[float(x) for x in np.quantile(mc, [.1, .5, .9])],
                                     frac_m_le_0p01=float((mc <= 0.01).mean()),
                                     e1=[o['m_cert'] for o in fb if abs(o['L'] - U) < 1e-9][:1])
    except FileNotFoundError:
        pass
    json.dump(rep, open(DIR + '/runs/final_summary.json', 'w'), indent=1)
    return rep


if __name__ == '__main__':
    rep = main()
    for k in ('n', 'validity', 'e1_copies', 'covw_full', 'covw_rob', 'covw_robg', 'covw_robx', 'cov_full_0.02', 'cov_full_0.05', 'cov_rob_0.02', 'cov_rob_0.05', 'cov_robx_0.02', 'cov_robg_0.02', 'cov_robg_0.05', 'cov_b1_0.02',
              'per_chain_outside_LOCAL_full', 'per_chain_outside_LOCAL_rob', 'box_absolute', 'box_type_basins', 'box_type_paths',
              'box_type_all', 'forcing_basins', 'transit', 'cov_by_deltaE1'):
        print(k, json.dumps(rep.get(k)))
