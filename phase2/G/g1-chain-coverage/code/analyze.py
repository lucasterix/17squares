"""aggregate pointwise chain values: slack distributions in L bins, coverage fractions, chain-deficient set."""
import sys, json, glob
import numpy as np
U = 4.675530093604550951634
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
EDGES = [0, 1e-4, 1e-3, 2e-3, 5e-3, 1e-2, 2e-2, 5e-2, 1e-1]


def load(fn):
    d = np.load(fn)
    D = d['data']; cols = list(d['cols'])
    out = {c: D[:, i] for i, c in enumerate(cols)}
    out['graph'] = d['graph']; out['groups'] = d['groups']
    return out


def cat(parts):
    out = {}
    for k in parts[0]:
        out[k] = np.concatenate([p[k] for p in parts])
    return out


def q(x, p):
    return float(np.quantile(x, p)) if len(x) else float('nan')


def binstats(S, gram):
    L = S['L']; c = S['c_' + gram]; s = L - c
    rows = []
    for a, b in zip(EDGES[:-1], EDGES[1:]):
        m = (L - U >= a) & (L - U < b)
        if m.sum() == 0:
            rows.append(dict(bin=[a, b], n=0)); continue
        rows.append(dict(bin=[a, b], n=int(m.sum()), slack_med=q(s[m], .5), slack_q10=q(s[m], .1), slack_q90=q(s[m], .9),
                         slack_max=float(s[m].max()), cU_med=q(c[m] - U, .5), cU_min=float((c[m] - U).min()),
                         frac_c_gt_U=float((c[m] > U).mean())))
    return rows


def coverage(S, gram, eps):
    L = S['L']; c = S['c_' + gram]
    m = (L - U <= eps) & (L - U >= -1e-9)
    return int(m.sum()), float((c[m] > U).mean()) if m.sum() else float('nan')


def deficient(S, gram, eps, labels=None):
    L = S['L']; c = S['c_' + gram]
    m = (L - U <= eps) & (c <= U)
    res = dict(n=int(m.sum()))
    if m.sum() == 0:
        return res
    blk = S['block'][m]
    res['block_hist'] = {('%.1f' % v if np.isfinite(v) else 'none'): int(n) for v, n in zip(*np.unique(np.round(blk, 1), return_counts=True))}
    res['n_axis_hist'] = {int(v): int(n) for v, n in zip(*np.unique(S['n_axis'][m], return_counts=True))}
    res['L_minus_U'] = dict(min=float((L[m] - U).min()), med=float(np.median(L[m] - U)), max=float((L[m] - U).max()))
    res['c_minus_U'] = dict(min=float((c[m] - U).min()), med=float(np.median(c[m] - U)))
    gv, gc = np.unique(S['graph'][m], return_counts=True)
    o = np.argsort(-gc)[:10]
    res['top_graphs'] = [(str(gv[i]), int(gc[i])) for i in o]
    pv, pc = np.unique(S['groups'][m], return_counts=True)
    o = np.argsort(-pc)[:10]
    res['top_tilt_profiles'] = [(str(pv[i]), int(pc[i])) for i in o]
    if labels is not None:
        lp = labels[m]
        v, n = np.unique(np.round(lp, 6), return_counts=True)
        o = np.argsort(-n)[:10]
        res['endpoint_basins'] = [(float(v[i]), int(n[i])) for i in o]
    return res


def main():
    parts = [load(f) for f in sorted(glob.glob(DIR + '/runs/paths_part*.npz'))]
    Pth = cat(parts)
    lab = np.load(DIR + '/data/path_labels.npz')
    Pth_lab = lab['Lpol'][Pth['idx'].astype(int)]
    Bas = load(DIR + '/runs/basins.npz')
    Cat = load(DIR + '/runs/catalogue.npz')
    rep = dict(n_paths=len(Pth['L']), n_basins=len(Bas['L']), n_catalogue=len(Cat['L']))
    # validity
    for nm, S in (('paths', Pth), ('basins', Bas), ('catalogue', Cat)):
        rep['validity_' + nm] = {g: dict(min_slack=float((S['L'] - S['c_' + g]).min()), n_neg=int(((S['L'] - S['c_' + g]) < -1e-9).sum()))
                                 for g in ('full', 'rob', 'b1')}
        rep['minsep_' + nm] = float(S['minsep'].min())
    for g in ('full', 'rob', 'b1'):
        rep['bins_paths_' + g] = binstats(Pth, g)
        rep['bins_catalogue_' + g] = binstats(Cat, g)
        rep['bins_basins_' + g] = binstats(Bas, g)
        for eps in (0.02, 0.05):
            rep['cov_%s_%g' % (g, eps)] = dict(paths=coverage(Pth, g, eps), catalogue=coverage(Cat, g, eps), basins=coverage(Bas, g, eps))
    for g in ('full', 'rob'):
        rep['deficient_paths_' + g] = deficient(Pth, g, 0.05, Pth_lab)
        rep['deficient_catalogue_' + g] = deficient(Cat, g, 0.1)
        rep['deficient_basins_' + g] = deficient(Bas, g, 0.1)
    # per-chain view (paths): fraction of chains all of whose records within U+0.02 have c>U
    ch = Pth['idx'].astype(int)
    d = np.load(DIR + '/data/paths.npz')
    key = d['fidx'][ch] * 10**8 + d['seed'][ch]
    for g in ('full', 'rob'):
        ok = {}
        for k, L, c in zip(key, Pth['L'], Pth['c_' + g]):
            if L - U <= 0.02:
                ok.setdefault(k, []).append(c > U)
        rep['per_chain_' + g] = dict(nchains=len(ok), frac_chains_all_gt=float(np.mean([all(v) for v in ok.values()])),
                                     frac_records_gt_mean_over_chains=float(np.mean([np.mean(v) for v in ok.values()])))
    # basin list with rob slack (lowest 30)
    o = np.argsort(Bas['L'])[:40]
    rep['basins_low'] = [dict(L=float(Bas['L'][i]), slack_full=float(Bas['L'][i] - Bas['c_full'][i]),
                              slack_rob=float(Bas['L'][i] - Bas['c_rob'][i]), slack_b1=float(Bas['L'][i] - Bas['c_b1'][i]),
                              block=float(Bas['block'][i]), groups=str(Bas['groups'][i])) for i in o]
    json.dump(rep, open(DIR + '/runs/analysis.json', 'w'), indent=1)
    return rep


if __name__ == '__main__':
    rep = main()
    print(json.dumps({k: v for k, v in rep.items() if k.startswith('cov_') or k.startswith('validity') or k.startswith('per_chain') or k.startswith('n_')}, indent=0)[:3000])
