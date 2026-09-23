"""adv_thm3.py -- adversary test of WALL.tex Theorem 3 (direction '=>': no container-aware <= 2-line
threshold rule certifies a point outside the (A)/(B) set), from the DEFINITION, with general (non-minimal)
rules: arbitrary directions (repetitions allowed), arbitrary thresholds (window half-widths X in [p_u, q_u)),
arbitrary line offsets compatible with the square, one or two lines, closed (chi >= h) or strict (chi > h)
hypotheses.  Exact arithmetic.  Independent of producer code.

For each random rule: G = {c' in Cont : hypotheses} (closure Hc = Cont cap closed windows, a polygon; for
strict hypotheses G = Cont cap OPEN windows, dense in Hc because the square's own centre lies in G).
Valid points p: for each n in {+-n1, +-n2}: sup_{c' in G} <p - c', n> < 1/2, which (sup over Hc = max over
its vertices) means  <p,n> + max_Hc <-c',n> < 1/2, or = 1/2 if the maximising face of Hc misses G.
We sample valid p (the centre and near-corners of the valid parallelogram and, for strict rules, the
boundary points where the sup is not attained) and require adv_core.certified(...) != [].
Also re-checks each sampled p against the definition (vertex test) and the window lemma at every tilt.

Usage: python -B adv_thm3.py [--n N] [--seed K]
"""
import sys, random, time
from fractions import Fraction as F
from adv_core import Tilt, tilt_t, certified, hyp_polygon, dot, DIR, verify_window_lemma, HALF, clip

E1B = F(38167, 81487)
E1C = F(31041, 93794)


def reps(C, S):
    return [(sa * a, sb * b) for (a, b) in ((C, S), (S, C)) for sa in (1, -1) for sb in (1, -1)]


def strictly_in_windows(pt, lines):
    return all(abs(dot(pt, DIR[u]) - t) < X for (u, t, X) in lines)


def main():
    N = int(sys.argv[sys.argv.index('--n') + 1]) if '--n' in sys.argv else 400
    seed = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 3
    rnd = random.Random(seed)
    tl = [E1B, E1C, F(1, 16), F(5, 32), F(1, 4), F(3, 8), F(13, 32)]
    tilts = []
    for t in tl:
        for (C, S) in reps(*tilt_t(t)):
            T = Tilt(C, S)
            verify_window_lemma(T)
            tilts.append(T)
    stats = dict(rules=0, valid_nonempty=0, pts=0, strict_boundary_pts=0, par=0)
    fails = []
    t0 = time.time()
    for it in range(N):
        T = rnd.choice(tilts)
        L = rnd.choice([F(2829, 1000), F(3), F(93417, 20000)])
        w = T.w
        tot = L - w
        small = [F(0), F(1, 10 ** 5), (T.c - T.s) / 3, T.c - T.s, T.s, F(937, 1000), w / 2]
        gL = rnd.choice(small + [tot * F(rnd.randrange(0, 101), 100)])
        gL = min(gL, tot)
        if rnd.random() < 0.5:
            gL = tot - gL
        gB = min(rnd.choice(small + [tot * F(rnd.randrange(0, 101), 100)]), tot)
        if rnd.random() < 0.5:
            gB = tot - gB
        c_abs = (gL + w / 2, gB + w / 2)
        gaps = (gL, tot - gL, gB, tot - gB)
        k = rnd.choice([1, 2, 2, 2])
        strict = rnd.random() < 0.35
        lines = []
        for _ in range(k):
            u = rnd.choice('xysd')
            pu, qu = T.pl[u], T.qs[u]
            # window half-width X in [pu, qu) (strict: X in (pu, qu])
            r = rnd.choice([F(0), F(0), F(1, 10 ** 6), F(rnd.randrange(1, 100), 100)])
            X = pu + (qu - pu) * r
            if strict and X == pu:
                X = pu + (qu - pu) / 10 ** 5
            if X >= qu:
                X = qu - (qu - pu) / 10 ** 6
            # offset: centre inside the window (strictly for strict hypotheses), biased to the extremes
            e = rnd.choice([F(1), F(-1), F(rnd.randrange(-100, 101), 100)])
            if strict:
                e = e * F(999999, 1000000)
            t = dot(c_abs, DIR[u]) + e * X
            lines.append((u, t, X))
        stats['rules'] += 1
        if len(set(u for (u, _, _) in lines)) == 1:
            stats['par'] += 1
        Hc = hyp_polygon(T, L, c_abs, lines)
        assert Hc, 'centre must satisfy the hypotheses'
        # valid set in the frame a_k = <p, n_k>: for n in N4 compute M_n = max_Hc <-c', n>
        cand = []
        bounds = {}
        for idx, n in enumerate(T.N4):
            vals = [dot((-h[0], -h[1]), n) for h in Hc]
            M = max(vals)
            arg = [Hc[j] for j in range(len(Hc)) if vals[j] == M]
            if len(arg) == 1:
                face_pt = arg[0]
            else:
                face_pt = ((arg[0][0] + arg[-1][0]) / 2, (arg[0][1] + arg[-1][1]) / 2)
            attained = (not strict) or strictly_in_windows(face_pt, lines)
            bounds[idx] = (M, attained)
        # <p,n1> in (M(-n1)... ) : n = n1 gives <p,n1> < 1/2 - M_0 ; n = -n1 gives -<p,n1> < 1/2 - M_1
        hi1, lo1 = HALF - bounds[0][0], -(HALF - bounds[1][0])
        hi2, lo2 = HALF - bounds[2][0], -(HALF - bounds[3][0])
        if not (lo1 < hi1 and lo2 < hi2):
            # closed-case valid set empty (a strict rule could still have a degenerate valid set of
            # measure zero; counted, not sampled)
            if strict and (lo1 <= hi1 and lo2 <= hi2):
                stats['degenerate_strict'] = stats.get('degenerate_strict', 0) + 1
            continue
        stats['valid_nonempty'] += 1
        n1, n2 = T.n1, T.n2
        def P(a1, a2):
            return (a1 * n1[0] + a2 * n2[0], a1 * n1[1] + a2 * n2[1])     # n1, n2 orthonormal
        samples = []
        m1, m2 = (lo1 + hi1) / 2, (lo2 + hi2) / 2
        samples.append(P(m1, m2))
        for (s1, s2) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            a1 = m1 + s1 * (hi1 - lo1) / 2 * F(999, 1000)
            a2 = m2 + s2 * (hi2 - lo2) / 2 * F(999, 1000)
            samples.append(P(a1, a2))
        bpts = []
        if strict:
            # boundary points admitted because the sup is not attained
            for (s1, s2) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                ok1 = not bounds[0 if s1 > 0 else 1][1]
                ok2 = not bounds[2 if s2 > 0 else 3][1]
                a1 = hi1 if s1 > 0 else lo1
                a2 = hi2 if s2 > 0 else lo2
                if ok1 and ok2:
                    bpts.append(P(a1, a2))
                if ok1:
                    bpts.append(P(a1, m2))
                if ok2:
                    bpts.append(P(m1, a2))
        for p in samples + bpts:
            m = (p[0] - c_abs[0], p[1] - c_abs[1])
            # definition check of validity for closed windows (samples are interior, so valid either way)
            if p in samples:
                for h in Hc:
                    assert T.inQ((p[0] - h[0], p[1] - h[1]))
            stats['pts'] += 1
            if p in bpts:
                stats['strict_boundary_pts'] += 1
            if not certified(T, gaps, m):
                fails.append((it, 'valid rule certifies p but (A)/(B) test says no', str(T.C), str(T.S), str(L),
                              [str(g) for g in gaps], lines, strict, p))
        if it % 50 == 0:
            print('rule %d  pts %d  fails %d  [%.0fs]' % (it, stats['pts'], len(fails), time.time() - t0), flush=True)
    print('stats:', stats)
    for f in fails[:10]:
        print('FAIL', f)
    print('THM3 VERDICT:', 'NO RULE CERTIFIES OUTSIDE (A)/(B)' if not fails else 'COUNTEREXAMPLES: %d' % len(fails))


if __name__ == '__main__':
    main()
