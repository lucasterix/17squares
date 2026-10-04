"""snredock-pilot-check: recompute descriptive PILOT_REPORT numbers from the raw records/ledger (float, discovery only).

Own float classification of engine states (M4): tilt = |theta folded to (-pi/4, pi/4]| > 1/64 (float; flagged if within
1e-9 of 1/64), short-neighbour edges |c_i - c_j|^2 < 5/4 on the exact binary values (Fraction(float)), components by
union-find.  Also: P1 evaluation range, dilated exact-file ids, P2 tight sides, engine CPU range per P2 start.
Writes pc_report_claims_v1.json.  Never -O.
"""
import json, math, os, sys
from fractions import Fraction as F
if not __debug__:
    raise SystemExit('never run with -O')
HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.normpath(os.path.join(HERE, '..', 'snredock'))
H = math.pi / 2


def cls(poses):
    k, und = 0, 0
    for x, y, t in poses:
        a = abs(t - round(t / H) * H)
        if abs(a - 1 / 64) <= 1e-9:
            und += 1
        elif a > 1 / 64:
            k += 1
    c = [(F(x), F(y)) for x, y, t in poses]
    e = [(i, j) for i in range(17) for j in range(i + 1, 17) if (c[i][0] - c[j][0]) ** 2 + (c[i][1] - c[j][1]) ** 2 < F(5, 4)]
    par = list(range(17))

    def f(a):
        while par[a] != a:
            a = par[a]
        return a
    for i, j in e:
        par[f(i)] = f(j)
    return k, und, len(e), len({f(i) for i in range(17)})


ev = [json.loads(l) for l in open(os.path.join(SN, 'ledger', 'pilot_ledger.jsonl'), encoding='utf-8')]
ends = [e for e in ev if e['event'] == 'start_end' and e['stage'] == 'stageP']
agg = {'P1_initial': [], 'P1_best': [], 'P2_initial': [], 'P2_best': []}
for e in ends:
    arm = e['arm']
    for which, key in (('initial', 'initial_expanded'), ('best', 'best_expanded')):
        P = [tuple(float(v) for v in r) for r in e[key]]
        agg[f'{arm}_{which}'].append(cls(P))
summ = {}
for k, v in agg.items():
    summ[k] = {'k_range': [min(z[0] for z in v), max(z[0] for z in v)], 'undecided_total': sum(z[1] for z in v),
               'edges_range': [min(z[2] for z in v), max(z[2] for z in v)], 'components_range': [min(z[3] for z in v), max(z[3] for z in v)],
               'n_k17': sum(1 for z in v if z[0] == 17)}
p1 = [e for e in ends if e['arm'] == 'P1']
p2 = [e for e in ends if e['arm'] == 'P2']
dil = sorted(e['id'] for e in ends if e['outcome'] == 'SUCCESS' and F(e['L_exact']) != F(4675599, 1000000))
out = {'tool': 'pc_report_claims_v1.py', 'label': 'float discovery recount', 'M4_float': summ,
       'P1_evals_range': [min(e['evals'] for e in p1), max(e['evals'] for e in p1)], 'P1_steps_max': max(e['steps'] for e in p1),
       'stageP_dilated_success_ids': dil,
       'P2_tight_side_range': [min(float(e['tight_side']) for e in p2), max(float(e['tight_side']) for e in p2)],
       'P2_engine_cpu_range_s': [min(e['cost']['engine_cpu_s'] for e in p2), max(e['cost']['engine_cpu_s'] for e in p2)],
       'P2_best_tight_side_of_P2-019': next(float(e['tight_side']) for e in p2 if e['id'] == 'P2-019'),
       'any_S3_or_S4_true': any(e.get('S3') or e.get('S4') for e in ev if e['event'] == 'start_end'),
       'retention_events': sum(len(e.get('retention') or []) for e in ev if e['event'] == 'start_end')}
with open(os.path.join(HERE, 'pc_report_claims_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print(json.dumps(out, indent=1))
