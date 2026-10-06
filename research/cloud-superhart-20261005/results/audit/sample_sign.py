"""Audit-Stichprobe (NUMERISCH, unabhängig von den Prüfern): Ladung echter Kerne an zufälligen Stellungen eines
physischen Profil-Zertifikats direkt aus der Geometrie (ohne Spiegeltrick) gegen die zertifizierten Klassenminima."""
import json, sys, random, math
from fractions import Fraction as F
cert = json.load(open(sys.argv[1])); rep = json.load(open(sys.argv[2])); N = int(sys.argv[3]); random.seed(int(sys.argv[4]))
D = cert['coordinate_denominator']; L = float(F(cert['L'])); LD = int(F(cert['L']) * D); A = float(F(cert['A']))
pts = []; pw = []
for j, p in enumerate(cert['point_orbits']):
    x, y = p[0], p[1]
    oo = sorted({(a, b) for u, v in ((x, y), (y, x)) for a in (u, LD - u) for b in (v, LD - v)})
    pts += oo; pw += cert['point_image_weights'][j]
P = [(x / D, y / D) for x, y in pts]
rules = []
for e, g in enumerate(cert['threshold_orbits']):
    co = g.get('coefficients') or [1] * len(g['sets'][0]); k = g['threshold']; masks = g.get('winning_masks') or []
    for s, w in zip(g['sets'], cert['threshold_image_weights'][e]):
        if w: rules.append((s, co, k, masks, w))
gam = [int(c['gamma']) for c in rep['classes']]
def charge(cx, cy, th, B):
    c, s = math.cos(th), math.sin(th); h = B / 2
    inside = []
    for i, (x, y) in enumerate(P):
        u = (x - cx) * c + (y - cy) * s; v = -(x - cx) * s + (y - cy) * c
        inside.append(abs(u) < h and abs(v) < h)
    tot = sum(w for w, f in zip(pw, inside) if f and w)
    for s_, co, k, masks, w in rules:
        if masks:
            m = sum(1 << j for j, i in enumerate(s_) if inside[i]); fire = any((m & mk) == mk for mk in masks)
        else:
            fire = sum(a for a, i in zip(co, s_) if inside[i]) >= k
        if fire: tot += w
    return tot
worst = {}; wrong = {}
for ci, cl in enumerate(cert['classes']):
    if not cert['profile'][ci]: continue
    for pc in cl['pieces']:
        X0, X1, Y0, Y1 = (float(F(v)) * A for v in pc['box'])
        for _ in range(N):
            a, b, t, B = (float(F(v)) for v in random.choice(cl['entries']))
            th = 2 * math.atan(t); r = A * (math.cos(th) + math.sin(th)) / 2   # Parent-Halbhöhe (Mittelwinkel)
            cx = random.uniform(max(X0, r), min(X1, L - r)) if max(X0, r) < min(X1, L - r) else None
            cy = random.uniform(max(Y0, r), min(Y1, L - r)) if max(Y0, r) < min(Y1, L - r) else None
            if cx is None or cy is None: continue
            q = charge(cx, cy, pc['sign'] * th, B)
            key = (cl['name'], pc['sign']); worst[key] = min(worst.get(key, 1e30), q)
            if pc['sign'] == -1:
                q2 = charge(cx, cy, th, B); wrong[cl['name']] = min(wrong.get(cl['name'], 1e30), q2)
viol = 0
for (nm, sg), q in sorted(worst.items()):
    ci = [i for i, c in enumerate(cert['classes']) if c['name'] == nm][0]
    ok = q >= gam[ci]; viol += not ok
    print('%-18s Vorzeichen %+d  min Stichprobe %12d  Gamma %12d  %s' % (nm, sg, q, gam[ci], 'ok' if ok else 'VERLETZT'))
print('Kontrolle falsche Semantik (-Stück mit +theta): Klassen mit Wert < Gamma:',
      sum(1 for nm, q in wrong.items() if q < gam[[i for i, c in enumerate(cert['classes']) if c['name'] == nm][0]]), 'von', len(wrong))
print('Verletzungen:', viol)
