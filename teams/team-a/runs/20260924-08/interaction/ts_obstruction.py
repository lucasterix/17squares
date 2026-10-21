"""ts_obstruction.py -- exact obstruction: which committed C14 witnesses can NOT be cut by any one-direction
(line) interaction built from token ranges.

Own code (worker `interaction`, Team A run 20260924-08).  Exact Fractions throughout; no sampling.

For a witness (its T squares only) and a direction ('v' = all vertical lines, 'h' = all horizontal lines),
we try to construct for every token tau a CLOSED interval J_tau of length exactly 1 inside [0, V] with
  (a) J_tau contains the closure of the token's guaranteed core interval G_tau (strips_for_token),
  (b) the open interval int J_tau misses the open shadow (a, b) of every T square over the CLOSED
      guaranteed strip of tau (shadow = projection of T clipped to the strip; every open T chord on a line
      of the strip lies inside the open shadow),
  (c) int J_tau and int J_sigma are disjoint whenever the closed strips of tau and sigma intersect.
If such J exist for both directions, then for every line l of either direction the tokens guaranteed on l
have pairwise disjoint unit intervals containing their guaranteed core intervals, inside [0,V], avoiding all
T chords on l -- i.e. the witness satisfies every consequence of the one-direction facts (unit chords of
tokens containing their guaranteed core interval; disjointness; container), in particular Lemma TS2 on all
line pairs, anchored line packing, LP/RS/PW-type counts on band lines.  Such a witness can therefore only be
cut by a two-direction (2D) interaction.

Usage:  /opt/homebrew/bin/python3 ts_obstruction.py   -> one line per witness + OBSTRUCTION SUMMARY
"""
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tslib import V, strips_for_token  # noqa: E402
from ts_witnesses import witness_files, tokens_for, load_T, is_moving, RUNS  # noqa: E402


def clip_slab(poly, axis, lo, hi):
    """Clip a convex polygon (list of (x,y)) to lo <= coord <= hi (coord = x for 'v', y for 'h')."""
    idx = 0 if axis == 'v' else 1

    def clip(P, keep):
        out = []
        n = len(P)
        for i in range(n):
            A, B = P[i], P[(i + 1) % n]
            ka, kb = keep(A), keep(B)
            if ka:
                out.append(A)
            if ka != kb:
                fa = A[idx] - (lo if keep is ge else hi)
                fb = B[idx] - (lo if keep is ge else hi)
                lam = fa / (fa - fb)
                out.append((A[0] + lam * (B[0] - A[0]), A[1] + lam * (B[1] - A[1])))
        return out

    def ge(P):
        return P[idx] >= lo

    def le(P):
        return P[idx] <= hi
    P = clip(poly, ge)
    if P:
        P = clip(P, le)
    return P


def shadow(T, axis, lo, hi):
    """Closed shadow [a, b] of T over the closed slab, along the line direction; None if the slab meets
    T in at most a boundary segment of the slab (then no open chord of T lies on a line inside the slab)."""
    P = clip_slab(T.vertices(), axis, lo, hi)
    if len(P) < 3:
        return None
    oth = 1 if axis == 'v' else 0
    vals = [p[oth] for p in P]
    return (min(vals), max(vals))


def construct(Ts, toks, axis):
    """Greedy construction of the J's for one direction.  Returns (ok, detail)."""
    items = []
    for (lab, px, qy) in toks:
        for (ax, (lo, hi), thr) in strips_for_token(px, qy):
            if ax != axis:
                continue
            below_thr, above_thr = thr          # G = (above_thr, below_thr)
            shs = [sh for sh in (shadow(T, axis, lo, hi) for T in Ts) if sh is not None]
            items.append({'lab': lab, 'strip': (lo, hi), 'G': (above_thr, below_thr), 'sh': shs})
    # groups of tokens whose closed strips intersect (union-find)
    par = list(range(len(items)))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i]['strip'], items[j]['strip']
            if a[0] <= b[1] and b[0] <= a[1]:
                par[find(i)] = find(j)
    groups = {}
    for i in range(len(items)):
        groups.setdefault(find(i), []).append(items[i])
    detail = []
    for g in groups.values():
        g.sort(key=lambda it: it['G'][0])
        prev_end = Fr(0)
        for it in g:
            gl, gh = it['G']
            start = max(prev_end, gh - 1)
            # push start right past blocking shadows until stable
            changed = True
            while changed:
                changed = False
                for (a, b) in it['sh']:
                    if start < b and start + 1 > a:      # open (start,start+1) meets open (a,b)
                        start = b
                        changed = True
            ok = (start <= gl) and (start + 1 <= V) and (start + 1 >= gh)
            it['J'] = (start, start + 1)
            detail.append((it['lab'], axis, str(start), ok))
            if not ok:
                return False, detail
            prev_end = start + 1
    return True, detail


def verify(Ts, toks, axis, detail):
    """Independent re-check of the constructed J's (conditions (a)-(c))."""
    J = {lab: Fr(st) for (lab, ax, st, ok) in detail if ax == axis}
    info = []
    for (lab, px, qy) in toks:
        for (ax, (lo, hi), thr) in strips_for_token(px, qy):
            if ax != axis:
                continue
            st = J[lab]
            below_thr, above_thr = thr
            assert 0 <= st and st + 1 <= V
            assert st <= above_thr and st + 1 >= below_thr          # (a) J contains cl(G)
            for T in Ts:                                            # (b)
                sh = shadow(T, axis, lo, hi)
                if sh is not None:
                    assert st + 1 <= sh[0] or st >= sh[1], ("shadow hit", lab, sh, st)
            info.append((lab, lo, hi, st))
    for i in range(len(info)):                                      # (c)
        for j in range(i + 1, len(info)):
            a, b = info[i], info[j]
            if a[1] <= b[2] and b[1] <= a[2]:
                assert a[3] + 1 <= b[3] or b[3] + 1 <= a[3], ("J overlap", a[0], b[0])
    return True


def main():
    nobs = 0
    rows = []
    for f in witness_files():
        w = json.load(open(f))
        Ts = load_T(w)
        toks = tokens_for(w['si'], is_moving(w))
        res = {}
        for axis in ('v', 'h'):
            ok, det = construct(Ts, toks, axis)
            if ok:
                verify(Ts, toks, axis, det)
            res[axis] = (ok, det)
        name = os.path.relpath(f, RUNS)
        both = res['v'][0] and res['h'][0]
        nobs += both
        fail = [d for ax in ('v', 'h') for d in res[ax][1] if not d[3]]
        rows.append({'witness': name, 'one_direction_consistent': both,
                     'failing_token': fail[0][:2] if fail else None})
        print("%-58s %s" % (name, "ONE-DIRECTION CONSISTENT (needs a 2D interaction)" if both else
                            "one-direction construction fails at token %s axis %s" % fail[0][:2]))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(rows, open(os.path.join(HERE, "out", "ts_obstruction.json"), "w"), indent=1)
    print("OBSTRUCTION SUMMARY: %d witnesses are one-direction consistent (exact)" % nobs)


if __name__ == "__main__":
    main()
