"""Coverage check for Step 1: every frame pattern with f >= 12 (D4-canonical, Lemmas A/B) is
dominated by a verified certificate.

Certificates:
  * aggregate D4-invariant class profiles (interior/corner/side[/tilt splits]) -> PASS json
  * untied explicit patterns (f=12) -> PASS json
A pattern (corners C, side counts s_W, f = |C| + sum s_W, 17-f interior) is covered by
  - an aggregate certificate with the same corner count c = |C| whose profile is
    (interior n_i, corner c, side n_s) with n_s <= sum s_W, n_i >= 17 - f ... using
    monotonicity: extra side squares replace interior squares, valid if Gamma_side >= Gamma_int;
  - an untied certificate for a sub-pattern (same corners, s'_W <= s_W, |C|+sum s'=12), valid
    if every added side class W has Gamma_side_W >= Gamma_interior.
Prints uncovered patterns."""
import json, glob, sys
from frame_patterns import patterns, d4_images, canonical, WALLS

def load(fn):
    try:
        d = json.load(open(fn))
        return d if d.get('status') == 'PASS' else None
    except Exception:
        return None

agg = {}
for fn in glob.glob('iv_f12_*_verify.json'):
    v = load(fn)
    if not v: continue
    names = [c['name'] for c in v['classes']]
    g = {c['name']: c['gamma'] for c in v['classes']}
    prof = dict(zip(names, v['profile']))
    agg[fn] = (prof, g)
unt = {}
for fn in glob.glob('u12_*_uverify.json'):
    v = load(fn)
    if not v: continue
    tag = fn.replace('_uverify.json', '')
    spec = json.load(open(tag + '.json'))
    unt[tag] = (spec, {c['name']: c['gamma'] for c in v['classes']})

def covered(p):
    cs, sd = p
    f = len(cs) + sum(sd); ni = 17 - f
    for fn, (prof, g) in agg.items():
        if prof.get('corner', 0) != len(cs):
            continue
        nint = sum(v for k, v in prof.items() if k.startswith('interior'))
        if 'interior_high' in prof or 'interior_low' in prof:
            continue      # tilt-split sub-profiles need the full split family; handled separately
        if prof.get('side', 0) + len(cs) == 12 and f >= 12 and (f == 12 or g['side'] >= g['interior']):
            return 'agg:' + fn
    for tag, (spec, g) in unt.items():
        # sub-pattern test: same corner set up to D4 and side counts dominated
        sc = [c['name'][7:] for c in spec['classes'] if c['name'].startswith('corner_')]
        ss = {c['name'][5:]: c['n'] for c in spec['classes'] if c['name'].startswith('side_')}
        sub = (tuple(sorted(sc)), tuple(ss.get(w, 0) for w in WALLS))
        for img in d4_images(frozenset(cs), dict(zip(WALLS, sd))):
            if img[0] == sub[0] and all(a >= b for a, b in zip(img[1], sub[1])):
                extra = [w for w, a, b in zip(WALLS, img[1], sub[1]) if a > b]
                if all(g.get('side_' + w, -1) >= g['interior'] for w in extra):
                    return 'untied:' + tag
    return None

unc = []
for f in range(12, 17):
    for p in patterns(f):
        c = covered(p)
        if not c:
            unc.append((f, p))
print('certificates: aggregate', len(agg), 'untied', len(unt))
print('uncovered patterns:', len(unc))
for u in unc[:60]:
    print('  ', u)
