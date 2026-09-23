"""adv_tests.py -- adversarial exact TESTS of TI.tex Theorem 1 / Corollary 2 (tests, not proofs).
Adversary void-couple-adv, run 20260923-01.  Own code (adv_kernel.py); nothing of the producer imported.

Replay: python teams/team-b/runs/20260923-01/void-couple-adv/adv_tests.py
Last line: ADV TESTS: ALL PASS

T1-T5  hand-built exact configurations aimed at Theorem 1(a)/(b): flush edge-on-edge contacts, chords ending
       exactly at obstacles, vertex-on-edge contacts, squares on the walls, same-orientation obstacles
       collinear with F edges, cut lines along F edges and through obstacles, integer-length components.
T6     contact-snapped random packings (every square slid to contact along -x then -y, so most squares
       have exact flush or vertex-on-edge contacts), random proper subfamilies F of an orientation class,
       both edge directions and both signs of d, cuts along F edges, random w-ranges; identities
       sum actual = L^2 - N (whole, the two cut halves, three w-bands), cert <= actual per piece,
       capacity >= count, no chord crossing a component end, n_F <= floor|sigma|.
N1-N2  negative controls (the checks have teeth): a cut through an F interior and an overlapping pair
       must be detected.
"""
import os
import random
import sys
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adv_kernel import verts, axes, dot, proj, admissible, same_or, classes, ti, int_disjoint

FAILS = []
STATS = dict(configs=0, runs=0, pieces=0, sat_family_pieces=0, cut_runs=0, wrange_runs=0, integer_len_pieces=0)


def ok(c, m):
    if not c:
        FAILS.append(m)
        print('   FAILED:', m)
    return c


def sq(cx, cy, c=Fr(1), s=Fr(0)):
    return (Fr(cx), Fr(cy), Fr(c), Fr(s))


def exercise(name, S, L, fam, d, cut=None, wrange=None, expect_ok=True):
    r = ti(S, L, fam, d, cut=cut, wrange=wrange)
    STATS['runs'] += 1
    STATS['pieces'] += len(r['pieces'])
    STATS['sat_family_pieces'] += sum(1 for p in r['pieces'] if p['nf'] > 0 and p['act'] == p['cert'])
    STATS['integer_len_pieces'] += sum(1 for p in r['pieces'] if p['nf'] > 0 and p['ga'] == p['nf'] and p['gb'] == p['nf'])
    good = (not r['viol'] and all(p['cert'] <= p['act'] for p in r['pieces']) and r['cap'] >= r['count'])
    if expect_ok:
        ok(good, f'{name}: {r["viol"][:1]}')
    return r, good


def all_runs(name, S, L, rng=None, fam_choice=None):
    N = len(S)
    tot = L * L - N
    for idx in classes(S):
        fams = [idx] if fam_choice is None else fam_choice(idx)
        for fam in fams:
            c, s = S[idx[0]][2], S[idx[0]][3]
            ds = [(c, s), (-s, c), (-c, -s), (s, -c)]
            if rng is not None:
                ds = rng.sample(ds, 2)
            for d in ds:
                r, _ = exercise(f'{name} F={fam} d={d}', S, L, fam, d)
                ok(r['act'] == tot, f'{name}: whole identity F={fam}')
                # cuts along every F edge line that meets no F interior
                hs = set()
                for k in fam:
                    t0, t1 = proj(verts(S[k]), d)
                    hs.update((t0, t1))
                for k in range(N):
                    if k not in fam:
                        hs.update(dot(d, p) for p in verts(S[k]))
                hs = sorted(hs)
                if rng is not None and len(hs) > 4:
                    hs = rng.sample(hs, 4)
                for h in hs:
                    if any(proj(verts(S[k]), d)[0] < h < proj(verts(S[k]), d)[1] for k in fam):
                        continue
                    ra, _ = exercise(f'{name} cut le {h}', S, L, fam, d, cut=(h, 'le'))
                    rb, _ = exercise(f'{name} cut ge {h}', S, L, fam, d, cut=(h, 'ge'))
                    STATS['cut_runs'] += 1
                    ok(ra['act'] + rb['act'] == tot, f'{name}: cut halves partition the void (h={h})')
                    ok(ra['count'] + rb['count'] == len(fam), f'{name}: cut counts add up')
                # w-bands
                n = (-d[1], d[0])
                ws = sorted(set(dot(n, p) for k in range(N) for p in verts(S[k])))
                if len(ws) >= 2:
                    picks = [(ws[0], ws[-1])] if rng is None else [tuple(sorted(rng.sample(ws, 2)))]
                    for w1, w2 in picks:
                        if w1 == w2:
                            continue
                        big = Fr(10 ** 6)
                        parts = [exercise(f'{name} band', S, L, fam, d, wrange=wr)[0]
                                 for wr in ((-big, w1), (w1, w2), (w2, big))]
                        STATS['wrange_runs'] += 1
                        ok(sum(p['act'] for p in parts) == tot, f'{name}: w-bands partition the void')
                        ok(sum(p['count'] for p in parts) == len(fam), f'{name}: band counts add up')


def hand_built():
    print('T1-T5 hand-built configurations')
    # T1: perfect 3x3 grid, all flush contacts, everything on the walls
    S = [sq(Fr(1, 2) + i, Fr(1, 2) + j) for i in range(3) for j in range(3)]
    assert admissible(S, Fr(3))
    all_runs('T1 grid', S, Fr(3), fam_choice=lambda idx: [idx, idx[:4], [idx[4]]])
    # T2: 3x3 grid, centre square is a same-orientation obstacle (F = the other 8): components of length
    #     exactly 1 holding one chord that ends at the obstacle on both sides
    all_runs('T2 grid-centre', S, Fr(3), fam_choice=lambda idx: [[k for k in idx if k != 4], [0, 1, 2]])
    # T3: vertex-on-edge: tilted (4/5,3/5) square whose lowest vertex sits on the top edge of an axis
    #     square on the floor; chords of exact length 1 in components of length exactly 1 at x = 1/2
    c, s = Fr(4, 5), Fr(3, 5)
    T = sq(Fr(8, 5), Fr(17, 10), c, s)          # lowest vertex (3/2, 1) on the top edge of [1,2]x[0,1]
    S = [sq(Fr(1, 2), Fr(1, 2)), sq(Fr(3, 2), Fr(1, 2)), T, sq(Fr(5, 2), Fr(1, 2)), sq(Fr(7, 2), Fr(1, 2))]
    ok(admissible(S, Fr(4)), 'T3 admissible')
    ok(min(p[1] for p in verts(T)) == 1, 'T3 vertex on edge')
    all_runs('T3 vertex-on-edge', S, Fr(4))
    # T4: tilted square with an edge flush against an axis square's corner region and a wall contact
    T = sq(Fr(17, 10), Fr(7, 10), c, s)   # lowest vertex (1.6, 0) on the floor, left vertex (1, 0.8) on an edge
    S = [sq(Fr(1, 2), Fr(1, 2)), sq(Fr(1, 2), Fr(3, 2)), T, sq(Fr(7, 2), Fr(1, 2)), sq(Fr(7, 2), Fr(7, 2))]
    ok(admissible(S, Fr(4)), 'T4 admissible')
    all_runs('T4 floor vertex', S, Fr(4))
    # T5: two tilted squares of the same orientation flush edge-on-edge (F = both) between axis obstacles;
    #     and F = one of them with the other as a same-orientation obstacle
    u, v = (c, s), (-s, c)
    A = sq(2, 2, c, s)
    B = (A[0] + v[0], A[1] + v[1], c, s)         # flush along u-edge
    C2 = (A[0] + u[0], A[1] + u[1], c, s)        # flush along v-edge
    S = [A, B, C2, sq(Fr(1, 2), Fr(1, 2)), sq(Fr(9, 2), Fr(1, 2))]
    ok(admissible(S, Fr(5)), 'T5 admissible')
    all_runs('T5 tilted flush', S, Fr(5), fam_choice=lambda idx: [idx] + [[k] for k in idx] + [idx[:2]])


def slide_to_contact(S, k, u, L):
    """largest-magnitude t <= 0 such that S[k] - |t| u stays admissible (exact)."""
    A = S[k]
    PA = verts(A)
    lo = None
    for (x, y) in PA:
        for coord, uc in ((x, u[0]), (y, u[1])):
            if uc != 0:
                t1 = min((0 - coord) / uc, (L - coord) / uc)
                lo = t1 if lo is None else max(lo, t1)
    for j, B in enumerate(S):
        if j == k:
            continue
        PB = verts(B)
        I0 = I1 = None
        empty = False
        for a in axes(A) + axes(B):
            a0, a1 = proj(PA, a)
            b0, b1 = proj(PB, a)
            au = dot(a, u)
            if au == 0:
                if not (a0 < b1 and b0 < a1):
                    empty = True
                continue
            p, q = sorted(((b0 - a1) / au, (b1 - a0) / au))
            I0 = p if I0 is None else max(I0, p)
            I1 = q if I1 is None else min(I1, q)
        if empty or I0 is None or I0 >= I1:
            continue
        assert not (I0 < 0 < I1)
        if lo < I1 <= 0:
            lo = I1
    return lo


PYTH = [(Fr(1), Fr(0)), (Fr(4, 5), Fr(3, 5)), (Fr(12, 13), Fr(5, 13)), (Fr(8, 17), Fr(15, 17)), (Fr(20, 29), Fr(21, 29))]


def snapped_packing(rng):
    L = Fr(rng.choice([3, 4, 5])) + Fr(rng.randint(0, 3), 4)
    reps = rng.sample(PYTH, rng.choice([1, 2, 3]))
    if (Fr(1), Fr(0)) not in reps and rng.random() < 0.6:
        reps[0] = (Fr(1), Fr(0))
    S = []
    for _ in range(400):
        if len(S) >= int(L * L * Fr(7, 10)):
            break
        c, s = rng.choice(reps)
        q = (Fr(rng.randint(12, int(L * 16) - 12), 16), Fr(rng.randint(12, int(L * 16) - 12), 16), c, s)
        if any(not (0 <= x <= L and 0 <= y <= L) for x, y in verts(q)):
            continue
        if any(not int_disjoint(q, r) for r in S):
            continue
        S.append(q)
        k = len(S) - 1
        for u in ((Fr(1), Fr(0)), (Fr(0), Fr(1)), (Fr(1), Fr(0))):
            t = slide_to_contact(S, k, u, L)
            S[k] = (S[k][0] + t * u[0], S[k][1] + t * u[1], S[k][2], S[k][3])
    return L, S


def randomized(n=40, seed=923):
    print('T6 contact-snapped random packings')
    rng = random.Random(seed)
    contacts = 0
    for it in range(n):
        L, S = snapped_packing(rng)
        if len(S) < 2:
            continue
        ok(admissible(S, L), f'T6 packing {it} admissible')
        STATS['configs'] += 1
        for i in range(len(S)):
            for j in range(i + 1, len(S)):
                PA, PB = verts(S[i]), verts(S[j])
                if max(max(proj(PB, a)[0] - proj(PA, a)[1], proj(PA, a)[0] - proj(PB, a)[1])
                       for a in axes(S[i]) + axes(S[j])) == 0:
                    contacts += 1

        def famc(idx):
            out = [idx]
            if len(idx) >= 3:
                out.append(sorted(rng.sample(idx, len(idx) // 2)))
            return out
        all_runs(f'T6[{it}]', S, L, rng=rng, fam_choice=famc)
    print(f'    exact contacts (separation exactly 0) among T6 pairs: {contacts}')


def negative_controls():
    print('N1-N2 negative controls')
    S = [sq(Fr(1, 2) + i, Fr(1, 2)) for i in range(3)]
    # N1: cut through the interior of an F square must be flagged
    r, good = exercise('N1', S, Fr(3), [0, 1, 2], (Fr(1), Fr(0)), cut=(Fr(3, 2), 'le'), expect_ok=False)
    ok(not good, 'N1: cut through an F interior is detected')
    # N2: overlapping pair (not admissible): detected by a violation or by the identity
    S2 = [sq(Fr(1, 2), Fr(1, 2)), sq(Fr(1), Fr(1, 2)), sq(Fr(5, 2), Fr(5, 2), Fr(4, 5), Fr(3, 5))]
    r, good = exercise('N2', S2, Fr(3), [0, 1], (Fr(1), Fr(0)), expect_ok=False)
    ok((not good) or r['act'] != 9 - 3, 'N2: overlap detected')
    # N3: an obstacle overlapping an F square
    S3 = [sq(Fr(1, 2), Fr(1, 2)), sq(Fr(13, 10), Fr(1, 2), Fr(4, 5), Fr(3, 5))]
    r, good = exercise('N3', S3, Fr(3), [0], (Fr(0), Fr(1)), expect_ok=False)
    ok(not good, 'N3: chord crossing an obstacle detected')


def prop6_wording():
    """T7: Prop. 6 read literally ('keeps their common orientation') vs. a common rotation of F.
    F = P = {X}, L = 2.  X axis-parallel at the corner, d = (1,0): certificate 0.  X rotated to (4/5,3/5)
    about (1,1) (still admissible, F still has 'a common orientation'), d = (4/5,3/5): certificate > 0."""
    print('T7 Prop. 6 wording: a common rotation of F changes d and the certificate')
    L = Fr(2)
    X0 = [sq(Fr(1, 2), Fr(1, 2))]
    X1 = [sq(1, 1, Fr(4, 5), Fr(3, 5))]
    ok(admissible(X0, L) and admissible(X1, L), 'T7 both admissible')
    c0 = ti(X0, L, [0], (Fr(1), Fr(0)))['cert']
    c1 = ti(X1, L, [0], (Fr(4, 5), Fr(3, 5)))['cert']
    print(f'    certificate before {c0}, after common rotation {float(c1):.6f} (exact {c1})')
    ok(c0 == 0 and c1 > 0, 'T7 certificate changes under a common rotation (Prop. 6 needs fixed orientation)')


def main():
    prop6_wording()
    hand_built()
    randomized()
    negative_controls()
    print('   ', STATS)
    ok(STATS['runs'] > 500 and STATS['cut_runs'] > 100 and STATS['sat_family_pieces'] > 200, 'tests exercised')
    print('ADV TESTS:', 'ALL PASS' if not FAILS else f'{len(FAILS)} FAILED {FAILS[:4]}')


if __name__ == '__main__':
    main()
