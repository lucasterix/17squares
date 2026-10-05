"""CPU je Band-zuerst-Wurzel (F/schranke, 03.10.2026; nur lesend): Wurzel-LP (s0 und Wurzelrunden PRk, aus den Logs des
Hauptverzeichnisses, weil bf2 deren Zustände übernommen hat) + alle Knotenschritte des bf2-Baums (child/round/renorm-Logs) +
Zertifikatsprüfung (geschätzt: Laufzeiten aus logs/auto_cert2.log, 1 Kern).  usage: python3 tools/bf_cpu.py [BF=/root/schranke/bf2]"""
import os, re, sys, glob, json
M = '/root/schranke'; B = sys.argv[1] if len(sys.argv) > 1 else M + '/bf2'


def ut(f):
    try:
        txt = open(f, errors='replace').read()
    except OSError:
        return 0.0
    s = 0.0
    for k in ('User time (seconds):', 'System time (seconds):'):
        m = re.search(re.escape(k) + r'\s*([0-9.]+)', txt)
        if m:
            s += float(m.group(1))
    return s


certsec = {}
try:
    for line in open(os.path.join(B, 'logs', 'auto_cert2.log'), errors='replace'):
        m = re.match(r'^(\S+_r\.[0-9.]+)_[A-Z0-9]+\s+PY .* \| (\d+) s$', line.strip())
        if m:
            b = m.group(1); fam = b.split('_r.')[0]; rid = 'r.' + b.split('_r.')[1].split('.')[0]
            certsec[(fam, rid)] = certsec.get((fam, rid), 0) + int(m.group(2))
except OSError:
    pass
tot = 0.0
for p in sorted(glob.glob(os.path.join(B, 'state', 'tree_*.json'))):
    t = json.load(open(p)); fam, rid = t['fam'], t['root']
    root = ut(os.path.join(M, 'logs', 'restore_%s_%s.log' % (fam, rid)))
    root += sum(ut(f) for f in glob.glob(os.path.join(M, 'logs', 'round_%s_%s_PR*.log' % (fam, rid))))
    tree = sum(ut(f) for f in glob.glob(os.path.join(B, 'logs', '*_%s_%s.*.log' % (fam, rid))) if os.path.basename(f).startswith(('child_', 'round_', 'renorm_')))
    cert = certsec.get((fam, rid), 0)
    st = {}
    for n in t['nodes'].values():
        st[n['status']] = st.get(n['status'], 0) + 1
    h = (root + tree + cert) / 3600.0; tot += h
    print('%-7s %-5s Wurzel-LP %5.1f h  Baum %5.1f h  Zert. %4.1f h  = %5.1f CPU-h | %s' % (fam, rid, root / 3600, tree / 3600, cert / 3600, h,
          ' '.join('%s %d' % kv for kv in sorted(st.items()))))
print('Summe %.1f CPU-h' % tot)
