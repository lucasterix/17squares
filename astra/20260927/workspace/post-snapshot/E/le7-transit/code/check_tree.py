"""Independent check of the B-g1 window trees (runs/g10tree.jsonl): (1) every leaf chain certificate is accepted by the
copied g10 independent checker (check_chain.py, exit 0); (2) coverage: at every internal node the two children differ
from the parent only in the split square i, and their angle intervals [2 atan t -/+ w] cover the parent's (mpmath.iv
interval arithmetic, 60 digits); (3) all leaves share the root centres/half-widths and angle data recorded in the tree.
Negative control: a tree with one child's reference angle shifted by 3e-10 (gap in the coverage) must be rejected.
usage: check_tree.py <tree.jsonl> -> runs/check_tree.json, exit 0 iff all complete trees verify"""
import sys, os, json, subprocess, copy
from fractions import Fraction as Q
import mpmath
from mpmath import iv
iv.dps = 60
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
CHK = ME + '/code/g10check/check_chain.py'


def phi(t):
    q = Q(t)
    return 2 * iv.atan(iv.mpf(q.numerator) / q.denominator)


def cover_ok(tree):
    nodes = {tuple(tuple(p) for p in nd['path']): nd for nd in tree['nodes']}
    for key, nd in nodes.items():
        if nd.get('ok'):
            continue
        if 'split' not in nd:
            return False, 'open node without split %s' % (key,)
        i = nd['split']
        kids = [nodes.get(key + ((i, b),)) for b in (0, 1)]
        if any(kd is None for kd in kids):
            return False, 'missing child of %s' % (key,)
        for kd in kids:
            for j in range(len(nd['t'])):
                if j != i and (kd['t'][j] != nd['t'][j] or kd['w'][j] != nd['w'][j]):
                    return False, 'child differs off the split coordinate'
        P = phi(nd['t'][i]); wP = iv.mpf(Q(nd['w'][i]).numerator) / Q(nd['w'][i]).denominator
        iv_k = []
        for kd in kids:
            c = phi(kd['t'][i]); w = iv.mpf(Q(kd['w'][i]).numerator) / Q(kd['w'][i]).denominator
            iv_k.append((c - w, c + w))
        iv_k.sort(key=lambda a: float(a[0].mid))
        lo_ok = iv_k[0][0].b <= (P - wP).a          # left child's lower end below parent's lower end
        hi_ok = iv_k[1][1].a >= (P + wP).b
        mid_ok = iv_k[0][1].a >= iv_k[1][0].b
        if not (lo_ok and hi_ok and mid_ok):
            return False, 'coverage fails at node %s split %d' % (key, i)
    return True, 'ok'


def leaves_ok(tree):
    base = None
    for nd in tree['nodes']:
        if not nd.get('ok'):
            continue
        tag = ''.join('%d%s' % (i, 'ab'[b]) for i, b in nd['path']) or 'root'
        fn = [c for c in tree['leaf_certs'] if c.endswith('_%s.json' % tag)]
        if len(fn) != 1:
            return False, 'leaf cert missing for %s' % tag
        c = json.load(open(fn[0]))
        B0 = c['B0']
        if B0['t'] != nd['t'] or [str(abs(Q(v))) for v in B0['ehi']] != nd['w'] or [str(-Q(v)) for v in B0['elo']] != nd['w']:
            return False, 'leaf box data differ from tree node %s' % tag
        key = (tuple(B0['X']), tuple(B0['Y']), tuple(B0['rx']), tuple(B0['ry']))
        if base is None:
            base = key
        elif key != base:
            return False, 'leaves have different centre boxes'
        p = subprocess.run([PY, CHK, fn[0]], capture_output=True, text=True)
        if p.returncode != 0:
            return False, 'checker rejects %s' % fn[0]
    return True, 'ok'


rows = [json.loads(l) for l in open(sys.argv[1])]
out = []
allok = True
for t in rows:
    if not t['ok']:
        out.append(dict(k=t['k'], complete=False)); continue
    c1, m1 = cover_ok(t)
    c2, m2 = leaves_ok(t)
    # negative control: shift one child reference so that a gap opens
    nc = copy.deepcopy(t)
    shifted = False
    for nd in nc['nodes']:
        if nd['path']:
            i = nd['path'][-1][0]
            q = Q(nd['t'][i]); nd['t'][i] = str(q + Q(3, 10 ** 10) * (1 if nd['path'][-1][1] else -1)); shifted = True
            break
    cn, mn = cover_ok(nc) if shifted else (True, 'no internal node')
    out.append(dict(k=t['k'], complete=True, coverage=c1, coverage_msg=m1, leaves=c2, leaves_msg=m2, n_leaves=t['leaves'],
                    negctl_gap_rejected=(not cn) if shifted else None))
    allok &= c1 and c2 and ((not cn) if shifted else True)
json.dump(out, open(ME + '/runs/check_tree.json', 'w'), indent=1)
print(json.dumps(out))
sys.exit(0 if allok else 1)
