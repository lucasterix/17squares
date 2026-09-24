"""cons-class: EXACT class membership and status table for T(k, tau) from exact rational candidates.

Usage (from the cons-class directory):  python tools/class_membership_exact.py > logs/class_table_exact.json
Inputs: every exact/**/<stem>.json candidate whose <stem>.summary.json records master-verifier geometry PASS.
For each candidate (rational cos/sin, cos^2 + sin^2 = 1 exactly by the half-angle construction) it recomputes,
with Fractions only: the width |cos| + |sin| of every square, the exact count of squares with width <= tau for
tau in {W = 2289/2000, M = 5479/5000}, and exact comparisons L <= V (V = 11689/2500) and (via the summary,
master verifier Sturm comparison) L vs U. A packing with at least n squares of width <= tau lies in the class
N(n, tau) (designation is free), so the candidate is an exact upper bound on the N(n, tau) optimum for every
n <= #(width <= tau). T(k, tau): "every packing with L <= V has >= k squares of width > tau". A class
packing in N(18 - k, tau) with L <= V is an EXACT OBSTRUCTION to T(k, tau). Nothing else is inferred.
"""
import json
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
W, M, V = F(2289, 2000), F(5479, 5000), F(11689, 2500)
TAUS = {'W=2289/2000': W, 'M=5479/5000': M}


def main():
    cands = []
    for s in sorted((HERE / 'exact').rglob('*.summary.json')):
        summ = json.loads(s.read_text(encoding='utf-8'))
        if summ.get('geometry') != 'PASS':
            continue
        cpath = HERE / summ['candidate']
        d = json.loads(cpath.read_text(encoding='utf-8'))
        L = F(d['L'])
        sq = [(F(q['cos']), F(q['sin'])) for q in d['squares']]
        assert all(c * c + s2 * s2 == 1 for c, s2 in sq), 'cos^2+sin^2 != 1'
        widths = [abs(c) + abs(s2) for c, s2 in sq]
        narrow = {tn: sum(1 for w in widths if w <= t) for tn, t in TAUS.items()}
        cands.append({'candidate': cpath.relative_to(HERE).as_posix(), 'L': L, 'L_float': float(L), 'cmpU': summ['comparison_to_reference_U'],
                      'L_le_V': L <= V, 'narrow_count': narrow, 'source': summ.get('input')})
    classes, targets = [], []
    for tn in TAUS:
        for n in range(10, 18):
            mem = [c for c in cands if c['narrow_count'][tn] >= n]
            if not mem:
                classes.append({'tau': tn, 'n': n, 'best_exact_L': None})
                continue
            b = min(mem, key=lambda c: c['L'])
            classes.append({'tau': tn, 'n': n, 'wide_allowed': 17 - n, 'best_exact_L': str(b['L']), 'best_exact_L_float': b['L_float'],
                            'vs_U': b['cmpU'], 'L_le_V': b['L_le_V'], 'candidate': b['candidate'], 'source_record': b['source'],
                            'exact_narrow_count': b['narrow_count'][tn]})
        for k in range(1, 9):
            n = 18 - k
            b = next(c for c in classes if c['tau'] == tn and c['n'] == n)
            obst = bool(b.get('best_exact_L')) and b['L_le_V']
            targets.append({'target': 'T(%d, %s)' % (k, tn), 'class': 'N(%d, %s)' % (n, tn),
                            'status': 'EXACT OBSTRUCTION (verified class packing with L <= V)' if obst else 'not falsified within budget (no implication)',
                            'best_class_packing_L_float': b.get('best_exact_L_float'), 'witness_or_best': b.get('candidate')})
    out = {'tool': 'tools/class_membership_exact.py', 'definition': __doc__.strip().splitlines()[0], 'V': str(V),
           'n_candidates': len(cands), 'classes': classes, 'targets': targets,
           'notes': ['T(1,W) is accepted CM9; T(2,M) is Corollary M of H16-R3 (audited by both teams, master review pending); '
                     'this table neither proves nor uses them: "not falsified" has no implication.',
                     'Obstructions at k = 8 come from E1-level packings (E1 itself has exactly 7 squares of width > W and > M).',
                     'Labelled restricted experiment: class searches are not exhaustive.']}
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
