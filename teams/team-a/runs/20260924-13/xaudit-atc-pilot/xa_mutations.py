"""xa_mutations.py -- sensitivity of the auditor's checker xa_boxcheck.py (xaudit-atc-pilot).

Writes mutated copies of the producer certificate to the scratch directory given as argv[1] (default: $TMPDIR)
and runs xa_boxcheck.py on each; every mutation must be REJECTED, the unmutated copy ACCEPTED.
  X0 unmutated copy                              -> must PASS
  X1 a kept leaf relabelled as refuted on line 0  -> K6 must fail
  X2 a refuted leaf's line index moved by +164 (other axis) -> K6 must fail
  X3 root box Z widened by 1/1000 on the right   -> K3 must fail
  X4 sign +1                                     -> header must fail
  X5 preorder truncated by one entry             -> K5 must fail
  X6a four kept siblings merged into their kept parent, repeatedly (union of kept leaves UNCHANGED; a benign,
      semantically neutral rewrite)                -> must PASS
  X6 every refuted leaf relabelled kept (union = Z) -> K7 must fail (pair condition)
  X8 the refuted leaves at depth <= 7 relabelled kept -> K7 must fail
  X7 interval I_7 shifted by +1/2560000           -> K2 must fail
Usage: /opt/homebrew/bin/python3 xa_mutations.py [SCRATCH_DIR]   -> XA MUTATIONS PASS / FAIL
"""
import copy, gzip, json, os, subprocess, sys, tempfile
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, '..', 'atc-pilot', 'cert', 'atcbox_cert.json.gz')
OUT = sys.argv[1] if len(sys.argv) > 1 else tempfile.gettempdir()
base = json.load(gzip.open(CERT, 'rt'))


def run(c, name):
    fn = os.path.join(OUT, 'xa_mut_%s.json' % name)
    json.dump(c, open(fn, 'w'))
    r = subprocess.run(['/opt/homebrew/bin/python3', os.path.join(HERE, 'xa_boxcheck.py'), fn],
                       capture_output=True, text=True)
    os.remove(fn)
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ''
    fl = [l for l in r.stdout.splitlines() if l.startswith('FAIL')]
    return last, (fl[0] if fl else '')


def pre(c):
    return c['trees']['7']['preorder']


muts = []
muts.append(('X0', copy.deepcopy(base), True))
c = copy.deepcopy(base); p = pre(c); p[p.index(-2)] = 0; muts.append(('X1', c, False))
c = copy.deepcopy(base); p = pre(c); k = next(i for i, v in enumerate(p) if v >= 0); p[k] = (p[k] + 164) % 328
muts.append(('X2', c, False))
c = copy.deepcopy(base); z = c['trees']['7']['Z']; z[0][1] = str(Fr(z[0][1]) + Fr(1, 1000)); muts.append(('X3', c, False))
c = copy.deepcopy(base); c['sign'] = 1; muts.append(('X4', c, False))
c = copy.deepcopy(base); pre(c).pop(); muts.append(('X5', c, False))
# X6: replace the first internal node whose four children are all kept leaves by a kept leaf, repeatedly upward
c = copy.deepcopy(base); p = pre(c)
for _ in range(60):
    for i in range(len(p) - 4):
        if p[i] == -1 and p[i + 1:i + 5] == [-2, -2, -2, -2]:
            p[i:i + 5] = [-2]
            break
muts.append(('X6a', c, True))
c = copy.deepcopy(base); p = pre(c); p[:] = [(-2 if v >= 0 else v) for v in p]; muts.append(('X6', c, False))
c = copy.deepcopy(base); p = pre(c)
# relabel refuted leaves of depth <= 7: recompute depths along the preorder
dep_stack, out = [0], []
def walk(i, dep):
    v = p[i]
    if v == -1:
        j = i + 1
        for _ in range(4):
            j = walk(j, dep + 1)
        return j
    if v >= 0 and dep <= 7:
        p[i] = -2
    return i + 1
walk(0, 0)
muts.append(('X8', c, False))
c = copy.deepcopy(base); iv = c['intervals'][7]; c['intervals'][7] = [str(Fr(iv[0]) + Fr(1, 2560000)), iv[1]]
muts.append(('X7', c, False))
ok = True
for (name, c, should_pass) in muts:
    last, fl = run(c, name)
    passed = last == 'XA BOXCHECK PASS'
    good = passed == should_pass
    ok &= good
    print('%s %-9s %s %s' % (name, 'ACCEPTED' if passed else 'REJECTED', 'ok' if good else 'WRONG', fl[:110]))
print('XA MUTATIONS PASS' if ok else 'XA MUTATIONS FAIL')
