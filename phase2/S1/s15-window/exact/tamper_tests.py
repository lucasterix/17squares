"""Negative controls for check_window.py: tampered copies of a verified window tree must be REJECTED (exit 1),
and one valid re-encoding (refining a K leaf's slack grid N -> 2N with inherited codes) must be ACCEPTED.
Usage: python tamper_tests.py TREE.json OUTDIR"""
import sys, os, json, copy, subprocess, hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'float'))
import model_float as mf
from sample_leaves import replay as replay_leaves
PY = sys.executable

def run_checker(fn, theta=(0.45, 0.65)):
    r = subprocess.run([PY, os.path.join(HERE, 'check_window.py'), fn, '--theta', str(theta[0]), str(theta[1]),
                        '--control'], capture_output=True, text=True)
    last = [l for l in r.stdout.splitlines() if 'VERIF' in l or 'FAILED' in l or 'leaves verified' in l]
    return r.returncode, last[-2:] if last else r.stdout[-300:]

def main():
    src, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    T0 = json.load(open(src))
    toks = T0['tokens']
    def first(pred):
        for i, t in enumerate(toks):
            if pred(t): return i
        raise RuntimeError("no such token")
    cases = []
    # T1: flip one a-piece obstacle code of a K leaf ('Q' <-> '3', 'L' -> '3')
    i = first(lambda t: isinstance(t, list) and t[3].strip('-') != '')
    T = copy.deepcopy(T0); A = T['tokens'][i][3]; k = next(j for j, ch in enumerate(A) if ch != '-')
    T['tokens'][i][3] = A[:k] + {'Q': '3', '3': 'Q', 'L': 'Q'}[A[k]] + A[k + 1:]
    cases.append(('T1_flip_a_code', T, 'reject'))
    # T2: drop one W cell
    i = first(lambda t: isinstance(t, list) and len(t[6]) > 0)
    T = copy.deepcopy(T0); T['tokens'][i][6] = T['tokens'][i][6][1:]
    cases.append(('T2_drop_W_cell', T, 'reject'))
    # T3: halve S of a K leaf (the pieces no longer cover [0, Sigma])
    i = first(lambda t: isinstance(t, list))
    T = copy.deepcopy(T0); T['tokens'][i][2] = T['tokens'][i][2]/2
    cases.append(('T3_halve_S', T, 'reject'))
    # leaf boxes in token order (to pick leaves where the tampered claim is FALSE at the box centre, FLOAT)
    leafpos = [j for j, t in enumerate(toks) if not isinstance(t, int)]
    boxes = [b for b, _ in replay_leaves(toks, T0['domain'])]
    def centre_parts(j):
        b = boxes[leafpos.index(j)]; z = [(lo + hi)/2 for lo, hi in b]
        m, parts, p = mf.margin(z[0], np.array([z[1]]), np.array([z[2]]), np.array([z[3]]), 0.0, 0.0, 0.0, detail=True)
        return {k: float(np.asarray(v).ravel()[0]) for k, v in parts.items()}
    # T4: O1 leaf relabelled as container leaf C (container margin > 0 at the centre)
    i = next(j for j in leafpos if toks[j] == 'O1' and centre_parts(j)['C'] > 0)
    T = copy.deepcopy(T0); T['tokens'][i] = 'C'; T['leaves']['O1'] -= 1; T['leaves']['C'] = T['leaves'].get('C', 0) + 1
    cases.append(('T4_O1_to_C', T, 'reject'))
    # T5: header domain widened
    T = copy.deepcopy(T0); T['domain'][0] = [0.45, 0.66]
    cases.append(('T5_domain_header', T, 'reject'))
    # T6: last token removed (tree incomplete)
    T = copy.deepcopy(T0); T['tokens'] = T['tokens'][:-1]
    cases.append(('T6_truncated', T, 'reject'))
    # T7: all W cells removed
    T = copy.deepcopy(T0)
    for t in T['tokens']:
        if isinstance(t, list): t[6] = []
    cases.append(('T7_no_W_cells', T, 'reject'))
    # T8: replace a K leaf covering a-pieces by an 'O1' claim
    i = next(j for j in leafpos if isinstance(toks[j], list) and centre_parts(j)['O1'] > 0.05)
    T = copy.deepcopy(T0); key = 'K%d%s' % (toks[i][1], 'w' if toks[i][6] else '')
    T['tokens'][i] = 'O1'; T['leaves'][key] -= 1; T['leaves']['O1'] += 1
    cases.append(('T8_K_to_O1', T, 'reject'))
    # T9: a d-piece code changed from 'R' (O10) to 'H' (BH) (or '0' -> 'R')
    i = first(lambda t: isinstance(t, list) and any(ch in 'R0' for ch in t[5]))
    T = copy.deepcopy(T0); D = T['tokens'][i][5]; k = next(j for j, ch in enumerate(D) if ch in 'R0')
    T['tokens'][i][5] = D[:k] + {'R': 'H', '0': 'R'}[D[k]] + D[k + 1:]
    cases.append(('T9_flip_d_code', T, 'reject'))
    # T10: split token changed (dimension 2 -> 3) somewhere in the middle
    i = first(lambda t: t == 2)
    T = copy.deepcopy(T0); T['tokens'][i] = 3
    cases.append(('T10_split_dim', T, 'reject'))
    # P1 (positive control): refine one K1 leaf to N = 2 with inherited codes (still a valid certificate)
    i = first(lambda t: isinstance(t, list) and t[1] == 1 and not t[6])
    T = copy.deepcopy(T0); t = T['tokens'][i]
    t[1] = 2; t[3] = t[3]*2; t[4] = t[4]*2; t[5] = t[5]*2
    T['leaves']['K1'] -= 1; T['leaves']['K2'] = T['leaves'].get('K2', 0) + 1
    cases.append(('P1_refine_K1_to_K2', T, 'accept'))
    ok_all = True
    rows = []
    for name, T, expect in cases:
        fn = os.path.join(outdir, name + '.json')
        s = json.dumps(T); open(fn, 'w').write(s)
        rc, msg = run_checker(fn)
        good = (rc == 1) if expect == 'reject' else (rc == 0)
        ok_all &= good
        rows.append(dict(case=name, expect=expect, exit=rc, as_required=good,
                         sha256=hashlib.sha256(s.encode()).hexdigest(), msg=msg))
        print(f"{name:22s} expect {expect:6s} exit {rc}  {'OK' if good else 'NOT AS REQUIRED'}  {msg}")
    json.dump(rows, open(os.path.join(outdir, 'tamper_summary.json'), 'w'), indent=1)
    print("ALL NEGATIVE/POSITIVE CONTROLS AS REQUIRED" if ok_all else "CONTROL FAILURE")
    sys.exit(0 if ok_all else 1)

main()
