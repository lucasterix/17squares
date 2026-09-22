#!/usr/bin/env python
"""AUDIT: generate random EXACTLY-ADMISSIBLE configurations at the smallest
container that holds them, and emit witness files.  The engine must never prune
a box containing one of these, in any mode."""
from fractions import Fraction as F
import random, sys, os, struct, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exactcheck import sep_criterion, overlap_area, verts

def nxup(x):
    if x == 0.0: return struct.unpack('<d', struct.pack('<Q', 1))[0]
    b = struct.unpack('<Q', struct.pack('<d', x))[0]
    return struct.unpack('<d', struct.pack('<Q', b+1 if x > 0 else b-1))[0]

rng = random.Random(4242)
made = 0
manifest = []
trial = 0
while made < 40 and trial < 6000:
    trial += 1
    n = rng.choice([3, 4, 5, 6, 9])
    k = int(math.ceil(math.sqrt(n)))
    # pitch just over sqrt(2) so arbitrary angles are safe, plus random jitter
    pitch = F(rng.randrange(1420, 1800), 1000)
    jit = (pitch - F(1415, 1000)) / 3
    sqs = []
    cells = [(i, j) for i in range(k) for j in range(k)]
    rng.shuffle(cells)
    for (i, j) in cells[:n]:
        den = rng.choice([4, 8, 16, 64])
        t = F(rng.randrange(0, den + 1), den)
        dx = F(rng.randrange(-100, 101), 100) * jit
        dy = F(rng.randrange(-100, 101), 100) * jit
        sqs.append((pitch * i + dx, pitch * j + dy, t))
    # shift so the min vertex coordinate is 0 and take L = max vertex coordinate
    vs = [v for s in sqs for v in verts(s)]
    mnx = min(v[0] for v in vs); mny = min(v[1] for v in vs)
    sqs = [(s[0] - mnx, s[1] - mny, s[2]) for s in sqs]
    vs = [v for s in sqs for v in verts(s)]
    Lexact = max(max(v[0] for v in vs), max(v[1] for v in vs))
    L = nxup(float(Lexact))
    # round coordinates to f64 and re-verify exactly at the f64 container
    sqs = [(F(float(a)), F(float(b)), F(float(c))) for (a, b, c) in sqs]
    ok = True
    for s in sqs:
        for (px, py) in verts(s):
            if px < 0 or px > F(L) or py < 0 or py > F(L): ok = False
    if ok:
        for a in range(n):
            for b in range(a + 1, n):
                if overlap_area(sqs[a], sqs[b]) > 0: ok = False; break
                if not sep_criterion(sqs[a], sqs[b]): ok = False; break
            if not ok: break
    if not ok: continue
    name = "R%02d" % made
    with open(name + ".wit", "w") as f:
        f.write(" ".join(repr(float(s[0])) for s in sqs) + "\n")
        f.write(" ".join(repr(float(s[1])) for s in sqs) + "\n")
        f.write(" ".join(repr(float(s[2])) for s in sqs) + "\n")
    open(name + ".L", "w").write(repr(L))
    manifest.append((name, n, L))
    made += 1

with open("randfeas.manifest", "w") as f:
    for name, n, L in manifest:
        f.write("%s %d %r\n" % (name, n, L))
print("generated %d exactly-admissible random configurations (trials %d)" % (made, trial))
for name, n, L in manifest[:8]:
    print("  %s n=%d L=%.17g" % (name, n, L))
