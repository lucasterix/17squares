# occ_driver.py -- g8: build forbidden masks from proven minimal infeasible tile sets and run the counter.
import sys, os, json, subprocess, math, itertools
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(HERE, 'cpp', 'occ_count')

MAPS = [lambda a, b: (a, b), lambda a, b: (-a, b), lambda a, b: (a, -b), lambda a, b: (-a, -b),
        lambda a, b: (b, a), lambda a, b: (-b, a), lambda a, b: (b, -a), lambda a, b: (-b, -a)]

def norm(S):
    ma = min(a for a, b in S); mb = min(b for a, b in S)
    return tuple(sorted((a - ma, b - mb) for a, b in S))

def images(S):
    return sorted({norm([f(a, b) for a, b in S]) for f in MAPS})

def placements(shapes, n):
    out = set()
    for S in shapes:
        for T in images(S):
            wa = max(a for a, b in T) + 1; hb = max(b for a, b in T) + 1
            for oa in range(n - wa + 1):
                for ob in range(n - hb + 1):
                    m = 0
                    for a, b in T:
                        m |= 1 << ((a + oa) * n + (b + ob))
                    out.add(m)
    return sorted(out)

def minimal_only(ms):
    """drop masks that contain another mask (redundant)."""
    ms = sorted(set(ms), key=lambda m: bin(m).count('1'))
    keep = []
    for m in ms:
        if not any((m & k) == k for k in keep):
            keep.append(m)
    return keep

def cellmask(cells, n):
    m = 0
    for a, b in cells:
        m |= 1 << (a * n + b)
    return m

def d4_masks(cells, n):
    """all 8 images of a pattern on the n x n grid (maps about the grid centre)."""
    out = []
    for f in [lambda a, b: (a, b), lambda a, b: (n - 1 - a, b), lambda a, b: (a, n - 1 - b), lambda a, b: (n - 1 - a, n - 1 - b),
              lambda a, b: (b, a), lambda a, b: (n - 1 - b, a), lambda a, b: (b, n - 1 - a), lambda a, b: (n - 1 - b, n - 1 - a)]:
        out.append(cellmask([f(a, b) for a, b in cells], n))
    return out

def run(mode, n, N, masks, groups=(), weights=None, M=0):
    lines = ['%d %d' % (n, N), str(len(masks))] + [str(m) for m in masks]
    lines.append(str(len(groups)))
    for g in groups:
        lines.append(str(len(g)))
        lines += [str(m) for m in g]
    w = weights if weights is not None else [0] * (n * n)
    lines.append(' '.join(str(int(v)) for v in w))
    lines.append(str(int(M)))
    r = subprocess.run([BIN, mode], input='\n'.join(lines) + '\n', capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError('occ_count %s failed: %s' % (mode, r.stderr[-500:]))
    return r.stdout, r.stderr
