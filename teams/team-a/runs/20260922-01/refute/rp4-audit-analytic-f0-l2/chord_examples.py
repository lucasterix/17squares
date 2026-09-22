#!/opt/homebrew/bin/python3
"""Exact geometric tests of audit item 8 with actual rational-tilt unit squares.

For rows F1, F6, F11, F13 (the corollary rows and the tightest row) build type
T squares with exactly rational cos/sin (Pythagorean triples), tilt certified
inside (delta, beta] through enclosures of w(delta), w(beta) (w increasing).
Three tilts per row: just above delta (the left end of the T range that the
objection is about), in the middle, and as close to beta as the triple search
allows.  Also one type A square (tilt <= delta) and the tilt-zero square.

Each square is placed at the right wall (centre p = V - w/2, the extremal case
for the left endpoint) and at one interior position.  With Fractions only:
  G1  the K_R left endpoint alpha_R = p - ell_R(w)/2 equals V - 1 + e_R(w) at the
      wall and is <= V - 1 + E in every case (this is the disputed bound);
  G2  the open interior chord, computed by clipping the vertical line against
      the four half-planes of the square (independent of the lemma's formula),
      equals R exactly at x = alpha_R, is > R at alpha_R + eta and < R at
      alpha_R - eta (eta = 10^-9), and likewise at the right endpoint;
  G3  ell_R(w) >= S (visibility) and the lattice point q_3 = c + 3S lies in K_R
      for the wall square at c = c_-(1-1e-9) + ..., the window midpoint and
      c near c_+ (so the disputed bound really does what the proof needs);
  G4  A twin with H: alpha_H <= V - 1 + E, chord >= H just inside K_H.
  X   Out-of-hypothesis illustration (H_x = 0.92 violates 5H > V, so R_x > H_x):
      the auditor's intermediate inequality e_R(w(delta)) <= e_H(w(delta)) is
      FALSE there, yet the text's own argument max(0, e_R(w(beta))) >= e_R(w)
      on [1, w(beta)] still holds by convexity.  Labelled: not a counterexample
      to anything in thm:four; it separates the two derivations logically.

Replay: /opt/homebrew/bin/python3 chord_examples.py
Expected last line: "CHORD EXAMPLES: <n> checks, 0 failures".
Writes chord_examples_results.json.
"""
from fractions import Fraction as Fr
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_item8 import (V, PI_LO, PI_HI, angle_bounds, w_bounds_rad, parse_rows, build_params,
                         e_X, ell_X, TEX, HERE)

ETA = Fr(1, 10 ** 9)

def chord_open(c, q, u):
    """Open interior chord length of the unit square (cos c, sin q, c^2+q^2=1)
    on the vertical line at signed offset u from the centre.  Half-planes:
    |c u + q dy| < 1/2 and |-q u + c dy| < 1/2 in dy."""
    half = Fr(1, 2)
    los, his = [], []
    if q != 0:
        a, b = (-half - c * u) / q, (half - c * u) / q
        los.append(min(a, b)); his.append(max(a, b))
    else:
        if not (abs(c * u) < half):
            return Fr(0)
    if c != 0:
        a, b = (-half + q * u) / c, (half + q * u) / c
        los.append(min(a, b)); his.append(max(a, b))
    else:
        if not (abs(q * u) < half):
            return Fr(0)
    lo, hi = max(los), min(his)
    return hi - lo if hi > lo else Fr(0)

def lemma_chord(c, q, u):
    """Profile of lem:chord: plateau 1/c for |u| <= (c-q)/2, tail (w/2-|u|)/(cq)."""
    u = abs(u); w = c + q
    if u >= w / 2:
        return Fr(0)
    if q == 0:
        return Fr(1)
    if u <= (c - q) / 2:
        return 1 / c
    return (w / 2 - u) / (c * q)

def triples(limit):
    """Rational (cos, sin) with 0 < sin < cos from (m^2-n^2, 2mn, m^2+n^2)."""
    out = []
    for m in range(2, limit):
        for n in range(1, m):
            s, c, h = m * m - n * n, 2 * m * n, m * m + n * n
            if 0 < s < c:
                out.append((Fr(c, h), Fr(s, h)))
    return out

def window(p):
    b, S, E, ZH, ZR = p['b'], p['S'], p['E'], p['ZH'], p['ZR']
    Z = {1: ZH, 2: ZH, 3: ZR}
    Pm = {k: 1 + Fr(2 * k - 1, 2) * b for k in (1, 2, 3)}
    Pp = {k: V - 1 - Fr(7 - 2 * k, 2) * b for k in (1, 2, 3)}
    cmin = max([V - 1 + E - 3 * S] + [Pp[k] - Z[k] - k * S for k in (1, 2, 3)])
    cmax = min([S] + [Pm[k] + Z[k] - k * S for k in (1, 2, 3)])
    return cmin, cmax

def main():
    params = build_params(parse_rows(open(TEX).read()))
    T = triples(260)
    results = []
    examples = {}
    def rec(name, ok, detail=''):
        results.append((name, bool(ok), detail))

    for row in ('F1', 'F6', 'F11', 'F13'):
        p = params[row]
        H, R, E, S = p['H'], p['R'], p['E'], p['S']
        dlo, dhi = angle_bounds(p['delta'], p['delta_unit'])
        blo, bhi = angle_bounds(p['beta'], p['beta_unit'])
        wd_lo, wd_hi = w_bounds_rad(dlo, dhi)
        wb_lo, wb_hi = w_bounds_rad(blo, bhi)
        cmin, cmax = window(p)
        rec(f'{row} window width matches TeX |W|', cmax - cmin == p['width'], f'{cmax-cmin}')
        rec(f'{row} window nonempty', cmin < cmax)
        # certified T tilts: w in (wd_hi, wb_lo]
        Ts = [(c, q) for (c, q) in T if wd_hi < c + q <= wb_lo]
        Ts.sort(key=lambda cq: cq[0] + cq[1])
        As = [(c, q) for (c, q) in T if c + q <= wd_lo]
        As.sort(key=lambda cq: -(cq[0] + cq[1]))
        picks = {'T_low': Ts[0], 'T_mid': Ts[len(Ts) // 2], 'T_high': Ts[-1], 'A_high': As[0], 'A_zero': (Fr(1), Fr(0))}
        ex = {}
        for label, (c, q) in picks.items():
            w = c + q
            isT = label.startswith('T')
            X = R if isT else H
            ell = ell_X(X, w)
            positions = {'wall': V - w / 2, 'interior': V - w / 2 - Fr(1, 7)}
            for pos, pc in positions.items():
                alpha = pc - ell / 2
                tag = f'{row} {label} {pos} tilt={float(q/c)*180/3.14159265:.4f}deg'
                # G1 left endpoint bound (the disputed step)
                if pos == 'wall':
                    rec(f'{tag} G1 alpha_X == V-1+e_X(w)', alpha == V - 1 + e_X(X, w))
                rec(f'{tag} G1 alpha_X <= V-1+E', alpha <= V - 1 + E, f'alpha={float(alpha):.9f} bound={float(V-1+E):.9f}')
                rec(f'{tag} K_X inside [0,V]', alpha >= 0 and alpha + ell <= V)
                # G2 chord values via independent clipping
                ch_at = chord_open(c, q, alpha - pc)
                ch_in = chord_open(c, q, alpha + ETA - pc)
                ch_out = chord_open(c, q, alpha - ETA - pc)
                ch_rt = chord_open(c, q, alpha + ell - pc)
                ch_rt_in = chord_open(c, q, alpha + ell - ETA - pc)
                if q != 0:
                    rec(f'{tag} G2 chord(alpha) == X exactly', ch_at == X, f'{float(ch_at):.9f} vs {float(X):.9f}')
                    rec(f'{tag} G2 chord(alpha+eta) > X', ch_in > X)
                    rec(f'{tag} G2 chord(alpha-eta) < X', ch_out < X)
                    rec(f'{tag} G2 chord(right end) == X, inside > X', ch_rt == X and ch_rt_in > X)
                else:
                    # tilt zero: K = (p-1/2, p+1/2), chord 1 inside, 0 on the supporting edge line
                    rec(f'{tag} G2 tilt zero: chord(alpha)=0, chord inside = 1 >= H', ch_at == 0 and ch_in == 1 and 1 >= X)
                # lemma profile agrees with clipping on a small offset grid
                agree = all(chord_open(c, q, u) == lemma_chord(c, q, u) for u in [Fr(k, 40) * w / 2 for k in range(-40, 41)])
                rec(f'{tag} profile formula == clipping on 81 offsets', agree)
                # G3 visibility and the lattice point actually used by the proof
                if isT:
                    rec(f'{tag} G3 ell_R(w) >= S', ell >= S, f'ell={float(ell):.6f} S={float(S):.6f}')
                    if pos == 'wall':
                        for cl, cc in (('c_- + 1e-9', cmin + ETA), ('mid', (cmin + cmax) / 2), ('c_+ - 1e-9', cmax - ETA)):
                            q3 = cc + 3 * S
                            inK = alpha < q3 < alpha + ell
                            rec(f'{tag} G3 q_3 in K_R at c={cl}', inK and chord_open(c, q, q3 - pc) > R,
                                f'q3={float(q3):.6f} K_R=({float(alpha):.6f},{float(alpha+ell):.6f})')
                            # and only q_3 (q_2 = q_3 - S lies left of alpha): confirms Q* at the wall is seen on q_3 alone
                            rec(f'{tag} G3 q_2 not in K_R at c={cl}', not (alpha < q3 - S < alpha + ell))
                else:
                    rec(f'{tag} G4 ell_H(w) >= S', ell >= S)
                ex[f'{label}/{pos}'] = dict(cos=str(c), sin=str(q), w=str(w), centre=str(pc), alpha=str(alpha), ell=str(ell),
                                            bound_V_1_E=str(V - 1 + E), chord_at_alpha=str(ch_at))
        examples[row] = dict(cmin=str(cmin), cmax=str(cmax), wd=[str(wd_lo), str(wd_hi)], wb=[str(wb_lo), str(wb_hi)],
                             n_T_triples=len(Ts), examples=ex)

    # X: out-of-hypothesis illustration at the F6 angles (delta = 4 deg, beta = 8.2 deg), H_x = 0.92
    p = params['F6']
    Hx = Fr('0.92'); Rx = V - 4 * Hx
    dlo, dhi = angle_bounds(p['delta'], p['delta_unit']); blo, bhi = angle_bounds(p['beta'], p['beta_unit'])
    wd_lo, wd_hi = w_bounds_rad(dlo, dhi); wb_lo, wb_hi = w_bounds_rad(blo, bhi)
    rec('X label: 5H_x < V so R_x > H_x (outside thm:four hypotheses)', 5 * Hx < V and Rx > Hx and Rx < 1, f'H_x={Hx} R_x={Rx}')
    Ex = max(Fr(0), e_X(Hx, wd_lo), e_X(Hx, wd_hi), e_X(Rx, wb_lo), e_X(Rx, wb_hi))
    # auditor's intermediate inequality fails: e_R(w(delta)) > e_H(w(delta)) (diff increasing in w, evaluate at wd_lo > 1)
    rec('X auditor route fails: e_Rx(w(delta)) > e_Hx(w(delta)) certified', e_X(Rx, wd_lo) - e_X(Hx, wd_lo) > 0 and wd_lo > 1,
        f'e_R(wd)~{float(e_X(Rx, wd_lo)):.4e} e_H(wd)~{float(e_X(Hx, wd_hi)):.4e}')
    rec('X auditor route fails even against E_x: e_Rx(w(delta)) > e_Hx(w(delta)) and e_Hx(w(delta)) < 0', e_X(Hx, wd_hi) < 0)
    # text's route still holds: e_Rx(w(delta)) <= max(0, e_Rx(w(beta))) <= E_x
    rec('X text route holds: max over enclosure of e_Rx(w(delta)) <= max(0, e_Rx(w(beta))^-) ',
        max(e_X(Rx, wd_lo), e_X(Rx, wd_hi)) <= max(Fr(0), e_X(Rx, wb_lo)), '')
    rec('X text route: e_Rx <= E_x on [1, w(beta)^+] (convex, endpoints)', max(Fr(0), e_X(Rx, wb_hi)) <= Ex)

    fails = [r for r in results if not r[1]]
    out = dict(n_checks=len(results), n_fail=len(fails), checks=[dict(name=n, ok=o, detail=d) for n, o, d in results], examples=examples)
    with open(os.path.join(HERE, 'chord_examples_results.json'), 'w') as f:
        json.dump(out, f, indent=1)
    for n, o, d in results:
        if not o:
            print('FAIL', n, d)
    for row, e in examples.items():
        print(f"{row}: W=({float(Fr(e['cmin'])):.9f},{float(Fr(e['cmax'])):.9f}) wd=[{float(Fr(e['wd'][0])):.6f},{float(Fr(e['wd'][1])):.6f}] wb=[{float(Fr(e['wb'][0])):.6f},{float(Fr(e['wb'][1])):.6f}] T-triples={e['n_T_triples']}")
        for k, v in e['examples'].items():
            if k.endswith('/wall'):
                print(f"   {k:14s} w={float(Fr(v['w'])):.6f} alpha={float(Fr(v['alpha'])):.9f} <= {float(Fr(v['bound_V_1_E'])):.9f} chord(alpha)={float(Fr(v['chord_at_alpha'])):.6f} ell={float(Fr(v['ell'])):.6f}")
    print(f'CHORD EXAMPLES: {len(results)} checks, {len(fails)} failures')
    return 0 if not fails else 1

if __name__ == '__main__':
    sys.exit(main())
