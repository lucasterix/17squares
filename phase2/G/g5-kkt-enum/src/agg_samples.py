"""Aggregate the small-n multistart KKT samples (FLOAT)."""
import json, collections, glob, math, sys
import numpy as np

S_TRUE = {2: 2.0, 3: 2.0, 4: 2.0, 5: 2 + 0.5 ** 0.5, 6: 3.0, 7: 3.0, 8: 3.0, 9: 3.0, 10: 3 + 0.5 ** 0.5,
          11: 3.877083590022815, 12: 4.0, 13: 4.0, 16: 4.0}   # s(11..13): best known values (not proven); s(16)=4 (area)


def chao1(cnt):
    f1 = sum(1 for v in cnt.values() if v == 1)
    f2 = sum(1 for v in cnt.values() if v == 2)
    S = len(cnt)
    est = S + (f1 * f1 / (2 * f2) if f2 > 0 else f1 * (f1 - 1) / 2)
    return S, f1, f2, est


def acc_curve(keys, fracs=(0.1, 0.25, 0.5, 0.75, 1.0)):
    out = {}
    N = len(keys)
    for f in fracs:
        m = max(1, int(round(f * N)))
        out[str(f)] = len(set(keys[:m]))
    return out


res = {}
realized_by_k = collections.defaultdict(set)
realized_by_k_G1 = collections.defaultdict(set)
for n in range(3, 17):
    fn = '../out/samp_n%d.jsonl' % n
    try:
        R = [json.loads(l) for l in open(fn)]
    except FileNotFoundError:
        continue
    R.sort(key=lambda r: r['seed'])
    ok = [r for r in R if r.get('ok')]
    K = [r for r in ok if r.get('kkt') and r.get('canon')]
    s = {'runs': len(R), 'ok': len(ok), 'kkt': len(K), 'cpu_s': round(sum(r.get('cpu', 0) for r in R), 1)}
    sn = S_TRUE.get(n)
    Lmin = min(r['L'] for r in K)
    s['L_min'] = Lmin
    s['s_n'] = sn
    s['hits_s_n'] = sum(1 for r in K if abs(r['L'] - sn) < 1e-7)
    s['below_s_n'] = sum(1 for r in K if r['L'] < sn - 1e-9)
    s['L_levels'] = len(set(round(r['L'], 6) for r in K))
    for lev in ('G0', 'G1', 'G2'):
        cnt = collections.Counter(r['canon'][lev] for r in K)
        S, f1, f2, est = chao1(cnt)
        s[lev] = dict(S_obs=S, f1=f1, f2=f2, chao1=round(est, 1), coverage=round(1 - f1 / max(1, len(K)), 4))
    s['acc_G1'] = acc_curve([r['canon']['G1'] for r in K])
    for dl in (0.0, 0.01, 0.05, 0.1, 0.2):
        sel = [r for r in K if r['L'] <= sn + dl + 1e-7]
        cnt = collections.Counter(r['canon']['G1'] for r in sel)
        S, f1, f2, est = chao1(cnt)
        s['win_%g' % dl] = dict(samples=len(sel), S_obs=S, chao1=round(est, 1),
                                levels=len(set(round(r['L'], 6) for r in sel)))
    for eps in (0.005, 0.01, 0.02, 0.05):
        sel = [r for r in K if r['L'] <= sn * (1 + eps) + 1e-7]
        cnt = collections.Counter(r['canon']['G1'] for r in sel)
        S_, f1, f2, est = chao1(cnt)
        s['rel_%g' % eps] = dict(samples=len(sel), S_obs=S_, f1=f1, f2=f2, chao1=round(est, 1),
                                 levels=len(set(round(r['L'], 6) for r in sel)))
    # equal-effort comparison: first N0 KKT samples
    for N0 in (500, 1000):
        if len(K) >= N0:
            cnt = collections.Counter(r['canon']['G1'] for r in K[:N0])
            S_, f1, f2, est = chao1(cnt)
            s['first%d' % N0] = dict(S_obs=S_, f1=f1, f2=f2, chao1=round(est, 1),
                                     levels=len(set(round(r['L'], 6) for r in K[:N0])))
    selw = [r for r in K if 4.640020 < r['L'] < 4.675530093604551]
    s['window_4.640020_U'] = dict(samples=len(selw), G1=len(set(r['canon']['G1'] for r in selw)),
                                  levels=len(set(round(r['L'], 6) for r in selw)))
    s['L_quantiles'] = [float(np.quantile([r['L'] for r in K], q)) for q in (0.0, 0.1, 0.5, 0.9, 1.0)]
    s['n_stressed'] = dict(sorted(collections.Counter(r['n_stressed'] for r in K).items()))
    s['frac_with_rattler'] = round(sum(1 for r in K if r['n_rattler'] > 0) / len(K), 3)
    s['kkt_all_selections_frac'] = round(sum(1 for r in K if r.get('kkt_all_selections')) / len(K), 4)
    s['wall_pairing_fail'] = sum(1 for r in K if not r.get('component_wall_pairing_ok'))
    s['cut_vertex_fail'] = sum(1 for r in K if r.get('square_cut_vertices', 0) > 0)
    s['multi_component'] = sum(1 for r in K if r.get('n_components', 1) > 1)
    s['Fy0_frac'] = round(sum(1 for r in K if min(r['Fx'], r['Fy']) < 1e-9) / len(K), 3)
    s['isostatic_generic'] = sum(1 for r in K if r['dim_flex1'] == 0 and r['dim_stress'] == 0)
    s['flex_pos_frac'] = round(sum(1 for r in K if r['dim_flex1'] > 0) / len(K), 3)
    s['two_contact_sq_frac'] = round(sum(1 for r in K if r['sq_two_contacts'] > 0) / len(K), 3)
    s['vertex_m_minus_3s1'] = dict(sorted(collections.Counter(r['vertex_m'] - (3 * r['vertex_s'] + 1)
                                                              for r in K if 'vertex_m' in r).items()))
    s['virtual_work_err_max'] = max(r['virtual_work_err'] for r in K)
    res[n] = s
    for r in K:
        if r['n_rattler'] == 0 and r.get('n_components', 1) == 1:
            realized_by_k[r['n_stressed']].add(r['canon']['G0'])
            realized_by_k_G1[r['n_stressed']].add(r['canon']['G1'])
res['realized_fully_stressed_by_k'] = {k: dict(G0=len(v), G1=len(realized_by_k_G1[k])) for k, v in sorted(realized_by_k.items())}
json.dump(res, open('../out/samples_summary.json', 'w'), indent=1)
for n, s in res.items():
    if n == 'realized_fully_stressed_by_k':
        print('realized fully stressed frameworks by k:', s)
        continue
    print('n=%d runs %d kkt %d Lmin %.9f s_n %.6f hits %d below %d levels %d G1 %s acc %s' % (
        n, s['runs'], s['kkt'], s['L_min'], s['s_n'], s['hits_s_n'], s['below_s_n'], s['L_levels'], s['G1'], s['acc_G1']))
    print('   win0 %s win0.05 %s win0.2 %s | nstr %s rat %.2f Fy0 %.2f iso %d flex %.2f two %.2f pairfail %d cutfail %d multi %d allsel %.3f' % (
        s['win_0'], s['win_0.05'], s['win_0.2'], s['n_stressed'], s['frac_with_rattler'], s['Fy0_frac'], s['isostatic_generic'],
        s['flex_pos_frac'], s['two_contact_sq_frac'], s['wall_pairing_fail'], s['cut_vertex_fail'], s['multi_component'],
        s['kkt_all_selections_frac']))
