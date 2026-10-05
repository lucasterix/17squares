"""Zeit in der 'toten Zone' der Runden (F/schranke, 05.10.2026).  Nur lesend.
In run_capped prüft eine Runde erst ab M < need - CHECK_BELOW (0,0005) und endet flach erst ab M >= need + ROUND_FLAT_MARGIN
(0,002).  Dazwischen kann sie weder ausschließen noch früh enden.  Je Rundenlog (logs/round_*.log der Bäume): Iterationen
und geschätzte Zeit (gedruckte Iterationen x 5 x t) mit obj in [need - lo, need + hi), dazu Endstatus.
usage: deadzone_scan.py FTDIR... [--lo 0.0005 --hi 0.002 --since-h 30]"""
import sys, os, re, json, glob, time, argparse
ap = argparse.ArgumentParser(); ap.add_argument('dirs', nargs='+'); ap.add_argument('--lo', type=float, default=0.0005)
ap.add_argument('--hi', type=float, default=0.002); ap.add_argument('--since-h', type=float, default=30)
a = ap.parse_args()
tot_all = 0.0; dz_all = 0.0; rows = []
for d in a.dirs:
    for f in glob.glob(os.path.join(d, 'logs', 'round_*.log')):
        if time.time() - os.path.getmtime(f) > a.since_h * 3600:
            continue
        need = None; tot = 0.0; dz = 0.0; status = None; n = 0; ndz = 0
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
                M = float(m.group(1)); t = float(m.group(2)) * 5
                tot += t; n += 1
                if need - a.lo <= M < need + a.hi:
                    dz += t; ndz += 1
        if need is None or n == 0:
            continue
        rows.append((dz, tot, os.path.basename(f), status, ndz, n, round(need)))
        tot_all += tot; dz_all += dz
rows.sort(reverse=True)
for r in rows[:25]:
    print('%7.0f s von %7.0f s (%3.0f %%) tote Zone  %-55s %-13s %d/%d Zeilen need %d' % (r[0], r[1], 100 * r[0] / max(1, r[1]), r[2][:55], r[3], r[4], r[5], r[6]))
print('Summe: tote Zone %.1f h von %.1f h Iterationszeit (%.0f %%), %d Runden' % (dz_all / 3600, tot_all / 3600, 100 * dz_all / max(1, tot_all), len(rows)))
