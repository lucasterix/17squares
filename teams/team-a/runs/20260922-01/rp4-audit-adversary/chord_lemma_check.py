"""Exact validation of Lemma lem:chord (CHORD_CORE_THEOREM.tex) on rational-rotation
squares, with the auditor's own polygon/line intersection (exact_geom.py):
for many rational m (tilt = 2 atan m in (0, pi/4)) and many rational offsets u,
compare the exact open vertical chord at x = p+u with the lemma's formula
(1/c for |u|<=(c-q)/2, (w/2-|u|)/(c q) for (c-q)/2<=|u|<w/2), and verify:
  chord >= H  for all |u| < ell_H(w)/2  (and = H at |u| = ell_H(w)/2),
  chord >  R  for all |u| < ell_R(w)/2  (and = R at |u| = ell_R(w)/2),
for several H in (1/2,1], R = V-4H. Also the tilt-0 case (chord 1 on the open
projection, 0 on the edge lines).
Replay: /opt/homebrew/bin/python3 chord_lemma_check.py
"""
from fractions import Fraction as Fr
from exact_geom import cs, vertical_chord, width
import random, json
V = Fr(11689, 2500)

def formula(c, q, u):
    w = c + q; u = abs(u)
    if u >= w/2: return Fr(0)
    if u <= (c - q)/2: return 1/c
    return (w/2 - u)/(c*q)

def main():
    random.seed(1); n_formula = 0; n_thresh = 0; fails = []
    ms = [Fr(k, 1000) for k in range(1, 415, 7)] + [Fr(1, 64), Fr(7, 97), Fr(1, 3), Fr(2, 5)]  # tilt < 45deg needs m < tan(22.5deg)=0.4142
    Hs = [Fr(1), Fr(9992, 10000), Fr(9759, 10000), Fr(947, 1000), Fr(94, 100)]  # all with 5H>V so 1/2<R<1
    p = Fr(5, 2)
    for m in ms:
        c, q = cs(m); w = c + q
        assert 0 < q < c
        for _ in range(12):
            u = Fr(random.randint(-10**6, 10**6), 10**6) * w/2
            exact = vertical_chord((p, Fr(3), m), p + u); form = formula(c, q, u)
            n_formula += 1
            if exact != form: fails.append(('formula', str(m), str(u), str(exact), str(form)))
        for H in Hs:
            R = V - 4*H
            for thr, val, strict in ((w - H*(w*w-1))/2, H, False), ((w - R*(w*w-1))/2, R, True):
                # inside the open zone: strictly greater than the threshold value (both cases)
                for frac in (Fr(0), Fr(1,2), Fr(9,10), Fr(999,1000)):
                    u = thr*frac; ch = vertical_chord((p, Fr(3), m), p + u); n_thresh += 1
                    if not (ch > val): fails.append(('inside', str(m), str(H), str(u), str(ch), str(val)))
                ch = vertical_chord((p, Fr(3), m), p + thr); n_thresh += 1
                if ch != val: fails.append(('boundary-equality', str(m), str(H), str(thr), str(ch), str(val)))
                ch = vertical_chord((p, Fr(3), m), p + thr + Fr(1, 10**6)); n_thresh += 1
                if not (ch < val): fails.append(('outside', str(m), str(H), str(ch), str(val)))
    # tilt zero
    sq0 = (p, Fr(3), Fr(0))
    z = [vertical_chord(sq0, p + u) for u in (Fr(0), Fr(499, 1000), Fr(-499, 1000))]
    e = [vertical_chord(sq0, p + Fr(1, 2)), vertical_chord(sq0, p - Fr(1, 2)), vertical_chord(sq0, p + Fr(501, 1000))]
    ok0 = all(v == 1 for v in z) and all(v == 0 for v in e)
    out = {'formula_checks': n_formula, 'threshold_checks': n_thresh, 'tilt_zero_ok': ok0, 'failures': fails}
    json.dump(out, open('chord_lemma_check.json', 'w'), indent=1)
    print('formula checks', n_formula, 'threshold checks', n_thresh, 'tilt0 ok', ok0, 'failures', len(fails))
    assert not fails and ok0

if __name__ == '__main__':
    main()
