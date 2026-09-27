"""rv-bisector: statement-level control through the arch checker's --single interface (node test on a hand-built box + basis).
TRUE box: tiny box around the Cantrell arch pattern (tR = tL = 37.05 deg, deviations 0) -> node test must PASS (bound ~ H_C > target).
FALSE box: same tilts, frame square Q3 rotated clockwise and Q4 counter-clockwise by ~0.7 deg (> the FLOAT window 0.605 deg)
-> the relaxed LP is below U there, so the node test must FAIL ('bound below target') whatever basis is given.
The basis is taken from my own LP solve (HiGHS active set) at the box centre; the checker rebuilds the rows itself."""
import sys, math, subprocess, json
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-bisector/code')
import numpy as np
from scipy.optimize import linprog
from spot_check import DEFS, build_rows, TARGET
CHK = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-bisector/code/nc/a0_orig'
defn = DEFS['arch']


def solve_with_basis(p):
    rows, nv, iL = build_rows(defn, p, 'bis', num=float, cosf=math.cos, sinf=math.sin)
    A = np.zeros((len(rows), nv)); b = np.zeros(len(rows))
    for i, (nm, co, rhs) in enumerate(rows):
        for j, v in co.items():
            A[i, j] = v
        b[i] = rhs
    c = np.zeros(nv); c[iL] = 1.0
    res = linprog(c, A_ub=A, b_ub=b, bounds=[(None, None)] * nv, method='highs-ds')
    assert res.status == 0, res.message
    slack = b - A @ res.x
    marg = res.ineqlin.marginals
    order = sorted(range(len(rows)), key=lambda i: (abs(marg[i]) < 1e-12, slack[i]))   # nonzero duals first, then tightest
    basis = []
    M = []
    for i in order:
        if slack[i] > 1e-9:
            break
        trial = M + [A[i]]
        if np.linalg.matrix_rank(np.array(trial)) == len(trial):
            M = trial; basis.append(rows[i][0])
        if len(basis) == nv:
            break
    assert len(basis) == nv, (len(basis), nv)
    return res.fun, basis


def single(lo, hi, basis):
    args = [CHK, '--single', '0']
    for nm in defn['params']:
        args += [repr(lo[nm]), repr(hi[nm])]
    args += ['--'] + basis
    p = subprocess.run(args, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip().splitlines()[-1]


def box(centre, halfw):
    lo = {nm: centre[nm] - halfw[nm] for nm in defn['params']}
    hi = {nm: centre[nm] + halfw[nm] for nm in defn['params']}
    return lo, hi


out = {}
tau = 37.05
base = {'a': 90 - tau, 'b': tau, 'r15': 0.0, 'r16': 0.0, 'd9': 0.0, 'd3': 0.0, 'd1': 0.0, 'd4': 0.0, 'd10': 0.0}
hw = {nm: 0.002 for nm in defn['params']}
v, basis = solve_with_basis(base)
lo, hi = box(base, hw)
rc, line = single(lo, hi, basis)
print('TRUE  box (arch pattern, tilts %.2f, deviations 0, half-width 0.002 deg): my LP = %.9f (target %.9f); checker: rc %d | %s' % (tau, v, TARGET, rc, line))
out['true_box'] = dict(my_lp=v, rc=rc, line=line, expected_rc=0)
for dev in (0.7, 1.0):
    p = dict(base); p['d3'] = -dev; p['d4'] = dev
    v2, basis2 = solve_with_basis(p)
    lo, hi = box(p, hw)
    rc2, line2 = single(lo, hi, basis2)
    print('FALSE box (Q3 cw / Q4 ccw by %.1f deg): my LP = %.9f (< target: %s); checker: rc %d | %s' % (dev, v2, v2 < TARGET, rc2, line2))
    out['false_box_%.1f' % dev] = dict(my_lp=v2, rc=rc2, line=line2, expected_rc=1)
    # the TRUE-box basis on the FALSE box (a basis the primary might have reused): must also fail
    rc3, line3 = single(lo, hi, basis)
    print('   with the TRUE-box basis: rc %d | %s' % (rc3, line3))
    out['false_box_%.1f_truebasis' % dev] = dict(rc=rc3, line=line3, expected_rc=1)
ok = all(v['rc'] == v['expected_rc'] for v in out.values())
json.dump(out, open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-bisector/runs/nc/single_nc.json', 'w'), indent=1)
print('SINGLE-NC', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
