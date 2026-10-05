"""Wartet auf das nächste neue Zertifikat (neue u*_ucert_pool.json) und meldet die Abdeckung für f=10,8."""
import glob, json, time, subprocess, os
from frame_patterns import patterns
SEEN = 'cert_report_seen.json'
seen = set(json.load(open(SEEN))) if os.path.exists(SEEN) else set(glob.glob('u*_ucert_pool.json'))
json.dump(sorted(seen), open(SEEN, 'w'))
k = lambda p: json.dumps([list(p[0]), list(p[1])])
TODO = {f: {k(p) for p in patterns(f)} for f in (10, 8)}
while True:
    new = sorted(set(glob.glob('u*_ucert_pool.json')) - seen)
    if new:
        time.sleep(60)  # Treiber den Status aktualisieren lassen
        break
    if subprocess.run(['pgrep', '-f', 'cover_driver4.py'], capture_output=True).returncode:
        print('Treiber beendet, kein neues Zertifikat.'); raise SystemExit
    time.sleep(120)
st = json.load(open('cover4_state_10_8.json'))
for pf in new:
    d = json.load(open(pf)); cert = d['certificate']
    exc = {k((tuple(r['pattern'][0]), tuple(r['pattern'][1]))) for r in d['coverage'] if r['excluded']}
    # neu = von diesem Zertifikat ausgeschlossen und nicht von einem anderen Zertifikat früher abgedeckt
    for f in (10, 8):
        mine = exc & TODO[f]
        newly = {p for p in mine if st['covered'].get(p, {}).get('by') in (cert, os.path.basename(cert), pf.replace('_pool', ''))}
        print(f'{cert}: f={f}: schließt {len(mine)} Muster aus, davon neu abgedeckt {len(newly)}')
seen |= set(new); json.dump(sorted(seen), open(SEEN, 'w'))
tot = {f: sum(1 for p in TODO[f] if p in st['covered']) for f in (10, 8)}
print('Stand gesamt: f=10 %d/76 abgedeckt, f=8 %d/103 abgedeckt; failed %d; running %s' % (tot[10], tot[8], len(st['failed']), list(st['running'].values())))
