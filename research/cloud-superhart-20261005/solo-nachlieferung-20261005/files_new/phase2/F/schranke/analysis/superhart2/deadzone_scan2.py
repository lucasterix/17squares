"""Wie deadzone_scan.py, aber getrennt nach Endstatus und mit der Zeit NACH dem ersten Flach-Abschnitt in der toten Zone
(15 gedruckte Iterationen ~ 75 It. ... hier: ab dem 3. aufeinanderfolgenden gedruckten Wert in der Zone mit |dM| < 2e-4)."""
import sys, os, re, json, glob, time
from collections import defaultdict
dirs = sys.argv[1:]; lo, hi = 0.0005, 0.002
agg = defaultdict(lambda: [0, 0.0, 0.0, 0.0, 0])   # status -> [n, tot, dz, after_flat, n_flat]
for d in dirs:
    for f in glob.glob(os.path.join(d, 'logs', 'round_*.log')):
        if time.time() - os.path.getmtime(f) > 48 * 3600:
            continue
        need = None; status = 'laufend'; seq = []
        for l in open(f, errors='replace'):
            if l.startswith('FIRST '):
                try:
                    r = json.loads(l[6:]); need = r['M_in'] - r['gap_in']
                except Exception:
                    pass
            elif l.startswith('RESULT '):
                try:
                    status = json.loads(l[7:]).get('status')
                except Exception:
                    pass
            m = re.search(r' it \d+ s\d+ \S+ obj=([-0-9.]+) .* t=([0-9.]+)', l)
            if m and need is not None:
                seq.append((float(m.group(1)), float(m.group(2)) * 5))
        if need is None or not seq:
            continue
        tot = sum(t for _, t in seq); dz = sum(t for M, t in seq if need - lo <= M < need + hi)
        # erster Punkt, an dem 3 gedruckte Werte in Folge in der Zone liegen und sich um < 2e-4 ändern
        after = 0.0; k0 = None
        for i in range(2, len(seq)):
            w = seq[i - 2:i + 1]
            if all(need - lo <= M < need + hi for M, _ in w) and max(M for M, _ in w) - min(M for M, _ in w) < 2e-4:
                k0 = i; break
        if k0 is not None:
            after = sum(t for _, t in seq[k0 + 1:])
        a = agg[status]; a[0] += 1; a[1] += tot; a[2] += dz; a[3] += after; a[4] += int(k0 is not None)
for s, (n, tot, dz, after, nf) in sorted(agg.items(), key=lambda z: -z[1][1]):
    print('%-14s Runden %4d (davon flach in der Zone %3d)  Iterationszeit %6.1f h  tote Zone %5.1f h  danach %5.1f h' % (s, n, nf, tot / 3600, dz / 3600, after / 3600))
