"""Alle Runden-Logs eines Wurzelfalls (F/schranke, 03.10.2026): für die ehrliche CPU-Bilanz eines Wurzelschlusses.

usage: source env.sh; python3 tools/root_logs.py FAM RID      -> Pfade (relativ zu S), nach Änderungszeit, eine je Zeile
Sucht round_<FAM>_<RID>_<TAG>.log in den Log-Verzeichnissen der Server-Archive, logs*, tmp/*, tmp/*/*, ft*/logs; doppelte
Kopien (gleiches TAG, gleiche CPU) zählen einmal.  Mitgezählt werden auch abgebrochene Runden und Varianten, nicht aber
Knoten eines Teilungsbaums (die stehen in der Baumdatei).
"""
import os, sys, glob, json, re
SDIR = os.environ['S']


def cpu_of(lp):
    res = None; ut = None
    for line in open(lp, errors='replace'):
        if line.startswith('RESULT '):
            try:
                res = json.loads(line[7:])
            except ValueError:
                pass
        m = re.match(r'\s*([\d.]+) real\s+([\d.]+) user\s+([\d.]+) sys', line)
        if m:
            ut = float(m.group(2)) + float(m.group(3))
        if line.startswith('CPU_SCHAETZUNG ') and ut is None:     # abgebrochene Läufe ohne time-Ausgabe: obere Schranke
            ut = float(line.split()[1])
    return (res or {}).get('cpu') or ut or 0.0


def root_logs(fam, rid):
    dirs = ['archive_servers/s17/logs', 'archive_servers/s18/logs', 'logs_s17', 'logs_s18', 'logs'] + \
        glob.glob(os.path.join(SDIR, 'tmp', '*')) + glob.glob(os.path.join(SDIR, 'tmp', '*', '*')) + \
        glob.glob(os.path.join(SDIR, 'ft*', 'logs')) + glob.glob(os.path.join(SDIR, 'archive_servers', '*', 'bf*', 'logs'))
    pre = 'round_%s_%s_' % (fam, rid)
    seen = {}
    for d in dirs:
        d = os.path.join(SDIR, d)
        if not os.path.isdir(d):
            continue
        for lp in glob.glob(os.path.join(d, pre + '*.log')):
            tag = os.path.basename(lp)[len(pre):-4]
            if '.' in tag:                      # Kindknoten r.j.k, nicht dieser Wurzelfall
                continue
            key = (tag, round(cpu_of(lp)))
            if key not in seen or os.path.getmtime(lp) < os.path.getmtime(seen[key]):
                seen[key] = lp
    return sorted(seen.values(), key=os.path.getmtime)


if __name__ == '__main__':
    for p in root_logs(sys.argv[1], sys.argv[2]):
        print(os.path.relpath(p, SDIR))
