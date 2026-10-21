"""xa_cert.py -- independent branch-and-bound certificate (auditor xaudit-rd-zone-2): m_W(t) >= theta on a bin.

Statement certified for a bin [a, b] (degrees) and a rational theta:
    for every tilt t in [a, b] and every centre z in R^2:  I_W(z + R_t Q0) >= theta ,
and hence (symmetry, see below) m_W(t) >= theta for every UNSIGNED tilt t in [a, b].

Reduction (re-derived in AUDIT_ZB.md, A5): the periodic weight W is invariant under s-translations,
under y -> 2o - y (maps signed tilt -t to t) and under the quarter turn (x,y) -> (2o - y, x) about the
band-cell centre (o,o) (it maps z + R_t Q0 to rho(z) + R_{t+90} Q0 = rho(z) + R_t Q0).  The four quarter
turns of o + [0, s/2]^2 tile the fundamental square o + [-s/2, s/2]^2.  So it suffices to treat signed
tilt +t, t in [a, b], and centres z in o + [0, s/2]^2.

Parametrisation: t = 2 atan(u); the bin is covered by u in [u_below(a), u_above(b)] (rigorous atan
brackets, xa_kernel).  A leaf is (u1, u2, box z0 + [-r, r]^2).  Containment lemma (Lemma IR, re-derived in AUDIT_ZB.md A5;
see there): with u0 in [u1, u2] rational, (c0, sn0) = rot_u(u0), m_i = tan(2 atan u_i), T0 = tan(2 atan u0),
TD = max((T0 - m1)/(1 + m1 T0), (m2 - T0)/(1 + m2 T0)), lam = 1/(1 + TD), every rational
0 < a <= lam/2 - r (c0 + sn0) gives a square K = z0 + {x n1 + y n2 : |x|,|y| <= a} contained in
z + R_t Q0 for all z in the box and all t in [2 atan u1, 2 atan u2].  Then I_W(z + R_t Q0) >= I_W(K)
(W >= 0), and I_W(K) is computed EXACTLY by Green's theorem (xa_kernel.Band.integral).  a is rounded
down to den * k / 2^90 (den = q^2 + p^2 for u0 = p/q) so that a c0, a sn0 are dyadic (small
denominators).  A leaf is accepted iff the exact I_W(K) >= theta.  Floats only choose where to split.
Children of a split cover the parent (u halved at the midpoint; box quartered).

Chunks: the domain is the product of n0 x n0 centre boxes and nu u-pieces (default 8, 8); each chunk is
certified independently and its result appended to OUT.jsonl (resumable; completed chunks are skipped).
Usage: xa_cert.py WEIGHT.json a b theta OUT.jsonl [time_budget_seconds]
"""
import sys, os, json, time, math, hashlib
from fractions import Fraction as Fr
from xa_kernel import (S, D, H, O, Band, load_weight, u_below, u_above, rot_u, tan2, simplest_in,
                       square_ccw)

K2 = 2 ** 90

def exact_leaf(B, u1, u2, zx, zy, r):
    w = u2 - u1
    u0 = simplest_in(u1 + w / 4, u2 - w / 4) if w > 0 else u1
    p, q = u0.numerator, u0.denominator
    den = q * q + p * p
    c0 = Fr(q * q - p * p, den); sn0 = Fr(2 * p * q, den)
    assert c0 * c0 + sn0 * sn0 == 1 and c0 > 0 and sn0 >= 0
    m1, m2, T0 = tan2(u1), tan2(u2), tan2(u0)
    assert m1 <= T0 <= m2
    TD = max((T0 - m1) / (1 + m1 * T0), (m2 - T0) / (1 + m2 * T0))
    lam = 1 / (1 + TD)
    amax = lam / 2 - r * (c0 + sn0)
    k = math.floor(amax * K2 / den)
    if k <= 0:
        return None
    a = Fr(den * k, K2)
    assert 0 < a <= amax
    poly = square_ccw(zx, zy, c0, sn0, a)
    return B.integral(poly), (u0, a)

def float_leaf(B, u1, u2, zx, zy, r):
    uf = (u1 + u2) / 2
    c0 = (1 - uf * uf) / (1 + uf * uf); sn0 = 2 * uf / (1 + uf * uf)
    m1 = 2 * u1 / (1 - u1 * u1); m2 = 2 * u2 / (1 - u2 * u2); T0 = sn0 / c0
    TD = max((T0 - m1) / (1 + m1 * T0), (m2 - T0) / (1 + m2 * T0))
    lam = 1 / (1 + TD)
    a = lam / 2 - r * (c0 + sn0)
    if a <= 0:
        return -1.0, lam, c0 + sn0
    P = [(zx + a * c0 - a * sn0, zy + a * sn0 + a * c0), (zx - a * c0 - a * sn0, zy - a * sn0 + a * c0),
         (zx - a * c0 + a * sn0, zy - a * sn0 - a * c0), (zx + a * c0 + a * sn0, zy + a * sn0 - a * c0)]
    return B.integralf(P), lam, c0 + sn0

def certify_chunk(B, theta, u1, u2, zx, zy, r, rmin=Fr(1, 10 ** 9), umin=Fr(1, 10 ** 15), max_nodes=3 * 10 ** 6):
    thf = float(theta)
    stack = [(u1, u2, zx, zy, r)]
    leaves = 0; nodes = 0; worst = None; fails = []
    h = hashlib.sha256()
    while stack:
        n = stack.pop(); nodes += 1
        a1, a2, x, y, rr = n
        f, lamf, wf = float_leaf(B, float(a1), float(a2), float(x), float(y), float(rr))
        if f >= thf - 1e-11:
            ex = exact_leaf(B, a1, a2, x, y, rr)
            if ex is not None and ex[0] >= theta:
                leaves += 1
                if worst is None or ex[0] < worst: worst = ex[0]
                h.update(f"{a1}|{a2}|{x}|{y}|{rr};".encode())
                continue
        et = (1 - lamf) / 2; eb = float(rr) * wf
        if et > eb and (a2 - a1) > umin:
            mid = (a1 + a2) / 2
            stack.append((a1, mid, x, y, rr)); stack.append((mid, a2, x, y, rr))
        elif rr > rmin:
            r2 = rr / 2
            for dx in (-1, 1):
                for dy in (-1, 1):
                    stack.append((a1, a2, x + dx * r2, y + dy * r2, r2))
        elif (a2 - a1) > umin:
            mid = (a1 + a2) / 2
            stack.append((a1, mid, x, y, rr)); stack.append((mid, a2, x, y, rr))
        else:
            fails.append([str(a1), str(a2), str(x), str(y), str(rr), f])
            if len(fails) > 5: break
        if nodes > max_nodes:
            fails.append(['too many nodes']); break
    return {'leaves': leaves, 'nodes': nodes, 'worst': str(worst) if worst is not None else None,
            'worst_f': float(worst) if worst is not None else None, 'hash': h.hexdigest(),
            'status': 'PASS' if not fails and leaves > 0 else 'FAIL', 'fails': fails[:3]}

def chunks(a_deg, b_deg, n0=8, nu=8):
    U1 = u_below(a_deg) if a_deg > 0 else Fr(0)
    U2 = u_above(b_deg)
    r0 = S / 2 / (2 * n0)
    us = [U1 + (U2 - U1) * k / nu for k in range(nu + 1)]
    out = []
    for i in range(n0):
        for j in range(n0):
            for k in range(nu):
                out.append((us[k], us[k + 1], O + r0 * (2 * i + 1), O + r0 * (2 * j + 1), r0, (i, j, k)))
    return U1, U2, out


def subchunks(u1, u2, zx, zy, r, nb, nu2):
    """exact tiling of one chunk (u-interval x box) into nb x nb sub-boxes and nu2 u-pieces."""
    rr = r / nb
    us = [u1 + (u2 - u1) * q / nu2 for q in range(nu2 + 1)]
    out = []
    for p in range(nb):
        for pp in range(nb):
            for q in range(nu2):
                out.append((us[q], us[q + 1], zx - r + rr * (2 * p + 1), zy - r + rr * (2 * pp + 1), rr, (p, pp, q)))
    return out

def main():
    wfn, a, b, th, ofn = sys.argv[1:6]
    budget = float(sys.argv[6]) if len(sys.argv) > 6 else 1e9
    a, b, th = Fr(a), Fr(b), Fr(th)
    X, wsha = load_weight(wfn)
    B = Band(X)
    U1, U2, ch = chunks(a, b)
    done = set()
    if os.path.exists(ofn):
        for line in open(ofn):
            J = json.loads(line)
            if J.get('kind') == 'chunk' and J['a'] == str(a) and J['b'] == str(b) and J['theta'] == str(th) and J['weight_sha256'] == wsha:
                done.add(tuple(J['id']))
    t0 = time.time()
    with open(ofn, 'a') as fo:
        for (u1, u2, zx, zy, r, cid) in ch:
            if cid in done: continue
            if time.time() - t0 > budget:
                print(f'budget reached; {len(done)}/{len(ch)} chunks done', flush=True); return
            t1 = time.time()
            res = certify_chunk(B, th, u1, u2, zx, zy, r)
            res.update({'kind': 'chunk', 'weight_sha256': wsha, 'a': str(a), 'b': str(b), 'theta': str(th),
                        'U1': str(U1), 'U2': str(U2), 'id': list(cid), 'u1': str(u1), 'u2': str(u2),
                        'zx': str(zx), 'zy': str(zy), 'r': str(r), 'sec': round(time.time() - t1, 2)})
            fo.write(json.dumps(res) + '\n'); fo.flush()
            done.add(cid)
            if res['status'] != 'PASS':
                print('CHUNK FAIL', cid, res['fails'], flush=True)
    print(f'bin [{a},{b}] theta {th}: all {len(ch)} chunks processed in this or earlier runs', flush=True)

if __name__ == '__main__':
    main()

# ---------------------------------------------------------------- checkpointed version (same logic)
def certify_chunk_ckpt(B, theta, u1, u2, zx, zy, r, ckpt, budget, rmin=Fr(1, 10 ** 9), umin=Fr(1, 10 ** 15),
                       max_nodes=3 * 10 ** 7, every=30.0):
    """Identical branch and bound, resumable: the unprocessed stack, counters, worst leaf and a CHAINED
    leaf hash (h <- sha256(h || leaf)) are saved to `ckpt` (atomic rename) every `every` seconds and when
    the time budget is reached.  A node is popped, then either accepted (leaf) or replaced by children
    covering it, so the saved stack always covers the unprocessed part of the chunk.
    Returns (result dict or None if incomplete)."""
    import time as _t
    thf = float(theta)
    if os.path.exists(ckpt):
        C = json.load(open(ckpt))
        stack = [tuple(Fr(v) for v in n) for n in C['stack']]
        leaves, nodes, fails = C['leaves'], C['nodes'], C['fails']
        worst = Fr(C['worst']) if C['worst'] is not None else None
        hh = C['hash']
    else:
        stack = [(u1, u2, zx, zy, r)]; leaves = 0; nodes = 0; worst = None; fails = []; hh = ''
    def save():
        tmp = ckpt + '.tmp'
        json.dump({'stack': [[str(v) for v in n] for n in stack], 'leaves': leaves, 'nodes': nodes,
                   'fails': fails, 'worst': str(worst) if worst is not None else None, 'hash': hh}, open(tmp, 'w'))
        os.replace(tmp, ckpt)
    t0 = _t.time(); tlast = t0
    while stack:
        if _t.time() - tlast > every:
            save(); tlast = _t.time()
            if _t.time() - t0 > budget:
                return None
        n = stack.pop(); nodes += 1
        a1, a2, x, y, rr = n
        f, lamf, wf = float_leaf(B, float(a1), float(a2), float(x), float(y), float(rr))
        if f >= thf - 1e-11:
            ex = exact_leaf(B, a1, a2, x, y, rr)
            if ex is not None and ex[0] >= theta:
                leaves += 1
                if worst is None or ex[0] < worst: worst = ex[0]
                hh = hashlib.sha256((hh + f"{a1}|{a2}|{x}|{y}|{rr};").encode()).hexdigest()
                continue
        et = (1 - lamf) / 2; eb = float(rr) * wf
        if et > eb and (a2 - a1) > umin:
            mid = (a1 + a2) / 2
            stack.append((a1, mid, x, y, rr)); stack.append((mid, a2, x, y, rr))
        elif rr > rmin:
            r2 = rr / 2
            for dx in (-1, 1):
                for dy in (-1, 1):
                    stack.append((a1, a2, x + dx * r2, y + dy * r2, r2))
        elif (a2 - a1) > umin:
            mid = (a1 + a2) / 2
            stack.append((a1, mid, x, y, rr)); stack.append((mid, a2, x, y, rr))
        else:
            fails.append([str(a1), str(a2), str(x), str(y), str(rr), f])
            if len(fails) > 5: break
        if nodes > max_nodes:
            fails.append(['too many nodes']); break
    res = {'leaves': leaves, 'nodes': nodes, 'worst': str(worst) if worst is not None else None,
           'worst_f': float(worst) if worst is not None else None, 'hash': hh,
           'status': 'PASS' if not fails and not stack and leaves > 0 else 'FAIL', 'fails': fails[:3]}
    if os.path.exists(ckpt): os.remove(ckpt)
    return res
