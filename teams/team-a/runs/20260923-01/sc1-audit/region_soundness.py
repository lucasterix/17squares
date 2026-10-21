"""sc1-audit: direct-geometry soundness test of the outer regions (exact rationals; a SANITY CHECK of the code,
not part of the proof, which is analytic -- see REPORT.md).

For selected leaves and exact rational orientations theta inside each leaf box (u = endpoints, midpoint, random
rationals) we build the EXACT admissible centre set R(theta) of one remaining square at that orientation:
  containment, fat-interval box (exact f(theta)), the 24 open rectangles, and (interior cells) the Lemma-2 quadrants
  with exact w(theta).
Its extreme points are intersections of CONTACT LINES, derived here from extreme VERTICES (square vertex on a
rectangle side line; rectangle corner on a square side line) -- not from the support-function octagon formula.
Admissibility of each candidate point is decided by EXACT INTERSECTION AREA (Sutherland-Hodgman clipping of the
square by each rectangle; interiors disjoint iff area 0).  Checks:
  (S1) every admissible candidate lies in my outer region R_out(leaf) (sc1_exact.region);
  (S2) the exact true SAT margin at (theta1, theta2): min over 8 branches of c(theta) - max sigma n.(z1-z2) over
       admissible extreme points (= exact max over R(theta), a linear functional attains its max at a vertex).
       Must be > 0 at every sampled pair for the theorem to hold there.
Replay: /opt/homebrew/bin/python3 region_soundness.py   (about 10 minutes; writes out/region_soundness.json)
"""
import json, os, random, sys, time
from fractions import Fraction as Fr
import sc1_exact as E

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', '..', '..', '..', 'archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B')


def square_vertices(z, fr):
    c, sn = fr
    u = (c, sn); v = (-sn, c)
    return [(z[0] + (su * u[0] + sv * v[0]) / 2, z[1] + (su * u[1] + sv * v[1]) / 2)
            for (su, sv) in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def clip_poly(poly, a, b, c0):   # keep a x + b y <= c0
    out = []
    m = len(poly)
    for i in range(m):
        P = poly[i]; Q = poly[(i + 1) % m]
        vp = a * P[0] + b * P[1] - c0; vq = a * Q[0] + b * Q[1] - c0
        if vp <= 0:
            out.append(P)
        if (vp < 0 < vq) or (vq < 0 < vp):
            t = vp / (vp - vq)
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out


def area(poly):
    m = len(poly)
    if m < 3:
        return Fr(0)
    return abs(sum(poly[i][0] * poly[(i + 1) % m][1] - poly[(i + 1) % m][0] * poly[i][1] for i in range(m))) / 2


def overlap_area(sq, rect):
    x1, x2, y1, y2 = rect
    P = sq
    for (a, b, c0) in ((1, 0, x2), (-1, 0, -x1), (0, 1, y2), (0, -1, -y1)):
        P = clip_poly(P, a, b, c0)
        if not P:
            return Fr(0)
    return area(P)


def admissible(z, fr, k, r, rects):
    w = abs(fr[0]) + abs(fr[1]); f = E.ffun(w)
    x, y = z
    if not (w / 2 <= x <= E.V - w / 2 and w / 2 <= y <= E.V - w / 2):
        return False
    if not (k * E.s + f / 2 <= x <= (k + 1) * E.s + E.d - f / 2 and r * E.s + f / 2 <= y <= (r + 1) * E.s + E.d - f / 2):
        return False
    if k in (1, 2) and r in (1, 2):
        R = x + w / 2 > (k + 1) * E.s + E.d; L = x - w / 2 < k * E.s
        T = y + w / 2 > (r + 1) * E.s + E.d; Bo = y - w / 2 < r * E.s
        if (R and T) or (L and Bo) or (L and T) or (R and Bo):
            return False
    sq = square_vertices(z, fr)
    for rc in rects:
        if overlap_area(sq, rc) != 0:
            return False
    return True


def contact_lines(fr, rc):
    """lines (a,b,c): a x + b y = c on which the centre lies when the square touches rectangle rc."""
    x1, x2, y1, y2 = rc
    offs = square_vertices((Fr(0), Fr(0)), fr)
    lines = []
    # extreme square vertex on a rectangle side line
    lines.append((Fr(1), Fr(0), x1 - max(o[0] for o in offs)))     # right-most vertex on x = x1
    lines.append((Fr(1), Fr(0), x2 - min(o[0] for o in offs)))     # left-most vertex on x = x2
    lines.append((Fr(0), Fr(1), y1 - max(o[1] for o in offs)))
    lines.append((Fr(0), Fr(1), y2 - min(o[1] for o in offs)))
    # extreme rectangle corner on a square side line: n.(p - z) = -1/2 for the outward normal n of the side
    corners = [(x1, y1), (x1, y2), (x2, y1), (x2, y2)]
    c, sn = fr
    for n in ((c, sn), (-c, -sn), (-sn, c), (sn, -c)):
        # side {q : n.(q - z) = 1/2}; rectangle on the far side touches with its corner minimising n.p
        pmin = min(n[0] * p[0] + n[1] * p[1] for p in corners)
        lines.append((n[0], n[1], pmin - Fr(1, 2)))                  # n.z = n.pmin - 1/2
    return lines


def exact_extreme_points(fr, k, r):
    w = abs(fr[0]) + abs(fr[1]); f = E.ffun(w)
    x0 = max(w / 2, k * E.s + f / 2); x1 = min(E.V - w / 2, (k + 1) * E.s + E.d - f / 2)
    y0 = max(w / 2, r * E.s + f / 2); y1 = min(E.V - w / 2, (r + 1) * E.s + E.d - f / 2)
    if x0 > x1 or y0 > y1:
        return [], []
    rects = E.rects(k, r)
    # keep rectangles that can meet a square centred in the box
    rel = [rc for rc in rects if not (rc[1] <= x0 - w / 2 or rc[0] >= x1 + w / 2 or rc[3] <= y0 - w / 2 or rc[2] >= y1 + w / 2)]
    lines = [(Fr(1), Fr(0), x0), (Fr(1), Fr(0), x1), (Fr(0), Fr(1), y0), (Fr(0), Fr(1), y1)]
    if k in (1, 2) and r in (1, 2):
        lines += [(Fr(1), Fr(0), (k + 1) * E.s + E.d - w / 2), (Fr(1), Fr(0), k * E.s + w / 2),
                  (Fr(0), Fr(1), (r + 1) * E.s + E.d - w / 2), (Fr(0), Fr(1), r * E.s + w / 2)]
    for rc in rel:
        lines += contact_lines(fr, rc)
    lines = list(set(lines))
    pts = set()
    for i in range(len(lines)):
        a1, b1, c1 = lines[i]
        for j in range(i + 1, len(lines)):
            a2, b2, c2 = lines[j]
            det = a1 * b2 - a2 * b1
            if det == 0:
                continue
            p = ((c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det)
            if x0 <= p[0] <= x1 and y0 <= p[1] <= y1:
                pts.add(p)
    adm = [p for p in pts if admissible(p, fr, k, r, rel)]
    return adm, rel


def in_hull(p, poly):
    """closed convex hull membership, exact (hull computed by monotone chain)."""
    P = sorted(set(poly))
    if len(P) == 1:
        return p == P[0]
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower = []
    for q in P:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0:
            lower.pop()
        lower.append(q)
    upper = []
    for q in reversed(P):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0:
            upper.pop()
        upper.append(q)
    H = lower[:-1] + upper[:-1]
    if len(H) == 2 or all(cross(H[0], H[1], q) == 0 for q in P):
        a, b = P[0], P[-1]
        return cross(a, b, p) == 0 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    return all(cross(H[i], H[(i + 1) % len(H)], p) >= 0 for i in range(len(H)))


def main():
    random.seed(20260923)
    out = {'leaves_tested': 0, 'orientations_tested': 0, 'admissible_points_tested': 0, 'S1_violations': [],
           'true_margin_min': None, 'true_margin_min_float': None, 'true_margin_argmin': None, 'pairs_tested': 0,
           'S2_nonpositive': []}
    picks = []
    for k in range(4):
        for r in range(4):
            L = [json.loads(l) for l in open(os.path.join(SRC, 'cert_k%dr%d.jsonl' % (k, r)))]
            ok = sorted([x for x in L if x['status'] == 'OK'], key=lambda x: x['margin'])
            sel = ok[:2] + random.sample(ok, 1)
            if (k, r) in ((0, 1), (0, 0), (1, 1)):
                sel = ok[:4] + random.sample(ok, 2)
            picks += sel
    t0 = time.time()
    for x in picks:
        k, r = x['k'], x['r']
        box = [(Fr(x['u1'][0]), Fr(x['u1'][1])), (Fr(x['u2'][0]), Fr(x['u2'][1]))]
        Aj = [E.angle_data(*box[0]), E.angle_data(*box[1])]
        Rj = [E.region(k, r, Aj[0]), E.region(k, r, Aj[1])]
        out['leaves_tested'] += 1
        samples = []
        for j in range(2):
            a, b = box[j]
            us = [a, b, (a + b) / 2, a + (b - a) * Fr(random.randint(1, 999), 1000)]
            sj = []
            for u in us:
                fr = E.frame(u)
                adm, _ = exact_extreme_points(fr, k, r)
                out['orientations_tested'] += 1
                for p in adm:
                    out['admissible_points_tested'] += 1
                    if not any(in_hull(p, P) for P in Rj[j]):
                        out['S1_violations'].append({'cell': [k, r], 'j': j, 'u': str(u), 'p': [str(p[0]), str(p[1])]})
                sj.append((fr, adm))
            samples.append(sj)
        # exact true SAT margin at orientation pairs (same index pairs)
        for i1 in range(len(samples[0])):
            for i2 in range(len(samples[1])):
                fr1, P1 = samples[0][i1]; fr2, P2 = samples[1][i2]
                if not P1 or not P2:
                    continue
                cosD = fr1[0] * fr2[0] + fr1[1] * fr2[1]; sinD = fr1[1] * fr2[0] - fr1[0] * fr2[1]
                c = Fr(1, 2) + (abs(cosD) + abs(sinD)) / 2
                worst = None
                for n in ((fr1[0], fr1[1]), (-fr1[1], fr1[0]), (fr2[0], fr2[1]), (-fr2[1], fr2[0])):
                    for sg in (1, -1):
                        m1 = max(sg * (n[0] * p[0] + n[1] * p[1]) for p in P1)
                        m2 = max(-sg * (n[0] * p[0] + n[1] * p[1]) for p in P2)
                        mg = c - (m1 + m2)
                        if worst is None or mg < worst:
                            worst = mg
                out['pairs_tested'] += 1
                if worst <= 0:
                    out['S2_nonpositive'].append({'cell': [k, r], 'leaf': [x['u1'], x['u2']], 'margin': float(worst)})
                if out['true_margin_min'] is None or worst < Fr(out['true_margin_min']):
                    out['true_margin_min'] = str(worst); out['true_margin_min_float'] = float(worst)
                    out['true_margin_argmin'] = {'cell': [k, r], 'leaf': [x['u1'], x['u2']], 'i1': i1, 'i2': i2}
        print('leaf %d/%d cell (%d,%d) done; S1 violations so far %d; min true margin %.6g; %.0fs'
              % (out['leaves_tested'], len(picks), k, r, len(out['S1_violations']), out['true_margin_min_float'] or 0,
                 time.time() - t0), flush=True)
        json.dump(out, open(os.path.join(HERE, 'out', 'region_soundness.json'), 'w'), indent=1)
    print('REGION SOUNDNESS:', 'PASS' if not out['S1_violations'] and not out['S2_nonpositive'] else 'FAIL',
          '| leaves', out['leaves_tested'], 'orientations', out['orientations_tested'], 'admissible extreme points',
          out['admissible_points_tested'], 'pairs', out['pairs_tested'], 'min true SAT margin', out['true_margin_min_float'])
    return 0 if not out['S1_violations'] and not out['S2_nonpositive'] else 1


if __name__ == '__main__':
    sys.exit(main())
