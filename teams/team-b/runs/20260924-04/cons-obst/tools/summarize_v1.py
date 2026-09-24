"""cons-obst summary, version summarize_v1 (floats; discovery statistics only).
usage: python tools/summarize_v1.py OUT.json RESULT.jsonl [RESULT.jsonl ...]   (place_v1 / place_v2 records)
Reports: screen statistics (screen/screen_v1.jsonl), and per runner version, arm, family and sub-family: counts,
final side < 4.70, U level (|L - U_float| <= 1e-9), below U_float, best side, feasibility at L_t, and
'obstacle arrangement kept' = after optimal assignment (min-sum, identity container symmetry, normalised
coordinates x/L) of the k initial obstacles to squares of the final packing, every matched cost
|dc|*L_t + fold(dtheta) <= 0.15."""
import json, sys, os, math, collections

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = 4.675530093604551


def fold(a):
    q = math.pi / 2
    a = a % q
    return min(a, q - a)


def hungarian(C):  # rectangular n <= m, min-sum assignment rows -> columns
    n, m = len(C), len(C[0])
    INF = float('inf')
    u = [0.0] * (n + 1); v = [0.0] * (m + 1); p = [0] * (m + 1); way = [0] * (m + 1)
    for i in range(1, n + 1):
        p[0] = i; j0 = 0; minv = [INF] * (m + 1); used = [False] * (m + 1)
        while True:
            used[j0] = True; i0 = p[j0]; delta = INF; j1 = 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = C[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur; way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]; j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta; v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]; p[j0] = p[j1]; j0 = j1
            if j0 == 0:
                break
    ans = [-1] * n
    for j in range(1, m + 1):
        if p[j]:
            ans[p[j] - 1] = j - 1
    return ans


def kept(rec, sets):
    ob = sets[rec['id']]['repaired']['U-1e-4']['obstacles']
    Lt = rec['L_t']
    fin = rec['final']['config']
    Lf = float(fin['L'])
    sq = [(float(s['x']) / Lf, float(s['y']) / Lf, float(s['theta'])) for s in fin['squares']]
    C = [[math.hypot(o[0] / Lt - s[0], o[1] / Lt - s[1]) * Lt + fold(o[2] - s[2]) for s in sq] for o in ob]
    a = hungarian(C)
    return max(C[i][a[i]] for i in range(len(ob)))


def main():
    out = sys.argv[1]
    sets = {s['id']: s for s in json.load(open(os.path.join(B, 'obstacles', 'sets_v1.json')))['sets']}
    scr = {json.loads(l)['id']: json.loads(l) for l in open(os.path.join(B, 'screen', 'screen_v1.jsonl'))}
    # screen statistics
    S = {}
    for t in ('U-1e-4', 'U-1e-3'):
        tab = collections.OrderedDict()
        for r in scr.values():
            x = r['targets'][t]
            for key in ('all', 'family:' + r['family'], 'sub:' + r['sub'], 'k:%d' % r['k']):
                d = tab.setdefault(key, {'n': 0, 'screened': 0, 'pass_b1': 0, 'pass_b64_65': 0, 'pass_b0923': 0})
                d['n'] += 1
                if x.get('status') != 'screened':
                    continue
                d['screened'] += 1
                for b in ('b1', 'b64_65', 'b0923'):
                    d['pass_' + b] += int(x[b]['pass'])
        S[t] = tab
    # margin histogram b0923 / b64_65 at U-1e-4
    marg = collections.Counter()
    for r in scr.values():
        x = r['targets']['U-1e-4']
        if x.get('status') == 'screened':
            marg[('b1', x['b1']['flow_min'] - r['m'])] += 1
            marg[('b64_65', x['b64_65']['flow_min'] - r['m'])] += 1
            marg[('b0923', x['b0923']['flow_min'] - r['m'])] += 1
    # placement
    recs = []
    for f in sys.argv[2:]:
        for l in open(f):
            if l.strip():
                recs.append(json.loads(l))
    rows = []
    for r in recs:
        rows.append({'runner': r['runner'], 'id': r['id'], 'arm': r['job']['arm'], 'family': r['family'], 'sub': r['sub'], 'k': r['k'],
                     'L': r['final']['L'], 'feasible_Lt': r['phaseB']['feasible_at_Lt'], 'EB': r['phaseB']['E'], 'kept': kept(r, sets),
                     'ntilt': r['final']['structure']['n_tilted_gt5deg'], 'evals': r['evals'], 'mins': r['minimizations'], 'ms': r['ms'],
                     'margin_b0923': scr[r['id']]['targets']['U-1e-4']['b0923']['flow_min'] - (17 - r['k']),
                     'margin_b64': scr[r['id']]['targets']['U-1e-4']['b64_65']['flow_min'] - (17 - r['k'])})

    def st(xs):
        Ls = sorted(x['L'] for x in xs)
        if not xs:
            return {'n': 0}
        best = min(xs, key=lambda x: x['L'])
        return {'n': len(xs), 'feasible_at_Lt': sum(x['feasible_Lt'] for x in xs), 'below_470': sum(L < 4.70 for L in Ls),
                'U_level_1e9': sum(abs(L - U) <= 1e-9 for L in Ls), 'below_U_float': sum(L < U for L in Ls), 'best_L': Ls[0], 'best_id': best['id'],
                'median_L': Ls[len(Ls) // 2], 'obstacles_kept_0.15': sum(x['kept'] <= 0.15 for x in xs),
                'U_level_and_kept': sum(abs(x['L'] - U) <= 1e-9 and x['kept'] <= 0.15 for x in xs),
                'evals': sum(x['evals'] for x in xs), 'minimizations': sum(x['mins'] for x in xs), 'cpu_ms': sum(x['ms'] for x in xs),
                'distinct_sides_below_470': sorted(set(round(L, 7) for L in Ls if L < 4.70))}
    P = collections.OrderedDict()
    for runner in sorted(set(x['runner'] for x in rows)):
        R = [x for x in rows if x['runner'] == runner]
        d = collections.OrderedDict()
        d['all'] = st(R)
        for key in ('arm', 'family', 'sub', 'k'):
            for v in sorted(set(x[key] for x in R)):
                d['%s:%s' % (key, v)] = st([x for x in R if x[key] == v])
        for key in ('margin_b0923', 'margin_b64'):
            for v in sorted(set(x[key] for x in R)):
                d['%s:%s' % (key, v)] = st([x for x in R if x[key] == v])
        P[runner] = d
    res = {'tool': 'tools/summarize_v1.py', 'screen': S, 'screen_margin_hist_U-1e-4': {'%s:%d' % k: v for k, v in sorted(marg.items())}, 'placement': P,
           'rows': rows}
    json.dump(res, open(os.path.join(B, out), 'w', encoding='utf-8', newline='\n'), indent=1)
    for runner, d in P.items():
        for key, v in d.items():
            if key.startswith(('all', 'arm', 'family', 'sub')):
                print(runner, key, {a: b for a, b in v.items() if a not in ('distinct_sides_below_470',)})


if __name__ == '__main__':
    main()
