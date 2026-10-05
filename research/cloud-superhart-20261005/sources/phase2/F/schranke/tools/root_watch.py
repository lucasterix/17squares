"""Wächter für die offenen Wurzelbäume (F/schranke, 02.10.2026).  Läuft je Rechner (tools/root_watch_loop.sh, alle 10 min).

usage: source env.sh; python3 tools/root_watch.py [--host s17] [--dry]
Konfiguration: data/root_trees.json  {"FAM RID": {"host": "s17", "opts": ["--par", "6", ...]}, ...}
Je Baum dieses Rechners:
  - Treiber tot, aber offene Arbeit (pending/running/error mit Wiederholung) -> Neustart mit den Optionen aus der
    Konfiguration (höchstens 3 je 6 h, sonst Problem 'restart_loop');
  - Probleme (state/root_watch_problems.json, Verlauf logs/root_watch.jsonl):
      error_final   Knoten mit ausgeschöpften Wiederholungen
      residual      Knoten ohne mögliche Teilung
      long_step     Rechenschritt über der Schwelle (rulecg 3 h, node_init/renorm 1,5 h, fresh_root 4 h, sonst 1 h)
      stall         Treiber lebt, aber seit 3 h kein Knoten fertig
      effort        Baum hat die nächste Aufwandsschwelle (EFFORT_STEP CPU-h aus den Schrittlogs, Standard 50) überschritten, ohne zu schließen
      diverging     Restschätzung (S-Modell) seit 4 h um > 20 % gestiegen bei >= 8 CPU-h in diesem Fenster
      memory        MemAvailable < 4 GB
      closed        Baum hat keine offenen Knoten mehr (Meldung, kein Fehler)
Jedes Problem hat einen Schlüssel; quittierte Schlüssel (state/root_watch_ack.json) erscheinen nicht mehr als neu.
Pause: slots/WATCH_PAUSE (bei manuellen Treiber-Neustarts anlegen, danach löschen) -> Lauf wie --dry.
"""
import os, sys, json, time, subprocess, argparse
SDIR = os.environ['S']; PY = os.environ['PY']
OPEN = ('pending', 'running', 'error', 'open_budget', 'residual')
CLOSED_LEAF = ('excluded', 'empty', 'excluded_semiburns_tied')
LONG = {'rulecg.py': 3 * 3600, 'node_init.py': 5400, 'renorm.py': 5400, 'fresh_root.py': 4 * 3600}


def etime_s(s):
    if s.isdigit():
        return int(s)
    d = 0
    if '-' in s:
        dd, s = s.split('-'); d = int(dd)
    p = [int(x) for x in s.split(':')]
    while len(p) < 3:
        p.insert(0, 0)
    return d * 86400 + p[0] * 3600 + p[1] * 60 + p[2]


def procs():
    if sys.platform == 'darwin':
        out = subprocess.run(['ps', '-Ao', 'pid=,etime=,args='], capture_output=True, text=True).stdout
    else:
        out = subprocess.run(['ps', '-eo', 'pid=,etimes=,args='], capture_output=True, text=True).stdout
    rows = []
    for line in out.splitlines():
        p = line.split(None, 2)
        if len(p) == 3:
            rows.append((int(p[0]), etime_s(p[1]), p[2].split()))
    return rows


def parse_state(path):
    b = os.path.basename(path)[:-4].split('_')
    return b[0] + '_' + b[1], '_'.join(b[2:-1]), b[-1]


def step_of(w):
    """(script, fam, nid) eines Rechenschritts oder None (nur die eigentlichen Python-Prozesse, nicht /usr/bin/time)"""
    if w[0] == '/usr/bin/time' or w[0] == 'nice':
        return None
    sc = next((x for x in w if x.startswith('tools/') and x.endswith('.py')), None)
    if sc is None:
        return None
    s = os.path.basename(sc); i = w.index(sc); a = w[i + 1:]
    try:
        if s in ('rulecg.py', 'renorm.py'):
            fam, nid, _ = parse_state(a[0]); return s, fam, nid
        if s in ('node_init.py', 'burns_leaf.py', 'census_node.py'):
            return s, a[a.index('--fam') + 1], a[a.index('--id') + 1]
        if s == 'fresh_root.py':
            return s, a[0], a[1]
    except (ValueError, IndexError):
        return None
    return None


def log_cpu_h(fam, rid, cache):
    """CPU des Baums aus den /usr/bin/time-Zeilen seiner Schrittlogs (Zwischenspeicher je Datei nach mtime)"""
    import glob, re
    tot = 0.0
    pat = re.compile(r'_%s_%s(?:\.[0-9]+)*[._]' % (re.escape(fam), re.escape(rid)))
    for p in glob.glob('logs/*_%s_%s*.log' % (fam, rid)):
        b = os.path.basename(p)
        if b.startswith(('tree_', 'treedrv_')) or not pat.search(b):
            continue
        try:
            mt = os.path.getmtime(p)
        except OSError:
            continue
        c = cache.get(b)
        if c is None or c[0] != mt:
            u = 0.0
            try:
                for line in open(p, errors='replace'):
                    if 'User time (seconds)' in line or 'System time (seconds)' in line:
                        u += float(line.split(':')[-1])
            except (OSError, ValueError):
                pass
            c = cache[b] = [mt, u]
        tot += c[1]
    return tot / 3600.0


def est_remaining(N):
    """grobe Restschätzung (wie tools/roots_report.py, VERMUTUNG): je offener Knoten S(g) = exp(1,52 + 42,3 g) mit der
    eigenen Lücke, sonst der Endlücke des nächsten ausgewerteten Vorfahren minus 0,0115"""
    import math

    def lg(n):
        if n.get('gap') is not None:
            return n['gap']
        for s in reversed(n.get('steps') or []):
            if s.get('gap') is not None:
                return s['gap']
        return None
    tot = 0.0
    for n in N.values():
        if n['status'] not in OPEN:
            continue
        g = lg(n)
        if g is None:
            q = N.get(n.get('parent'))
            while q is not None and lg(q) is None:
                q = N.get(q.get('parent'))
            g = lg(q) - 0.0115 if q is not None else None
        if g is not None:
            tot += math.exp(1.52 + 42.3 * max(0.0, g))
    return tot


def mem_avail_gb():
    try:
        for line in open('/proc/meminfo'):
            if line.startswith('MemAvailable:'):
                return int(line.split()[1]) / 1048576.0
    except OSError:
        pass
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--host', default=os.environ.get('WATCH_HOST', ''))
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    os.chdir(SDIR)
    if os.path.exists('slots/WATCH_PAUSE'):      # manueller Eingriff läuft: nur beobachten, nichts neu starten
        a.dry = True
    cfg = json.load(open('data/root_trees.json'))
    hp = 'state/root_watch_hist.json'
    hist = json.load(open(hp)) if os.path.exists(hp) else {}
    now = time.time(); ts = time.strftime('%Y-%m-%dT%H:%M:%S%z')
    P = procs()
    drivers = {}; dargs = {}
    for pid, et, w in P:
        if 'tools/tree_driver.py' in w:
            i = w.index('tools/tree_driver.py')
            if len(w) > i + 2:
                drivers[(w[i + 1], w[i + 2])] = pid; dargs[(w[i + 1], w[i + 2])] = w[i + 3:]
    steps = {}
    for pid, et, w in P:
        s = step_of(w)
        if s:
            steps.setdefault(s[1], []).append((s[0], s[2], et, pid))
    problems = []; actions = []; report = []
    eff_step = float(os.environ.get('EFFORT_STEP', '50'))
    cp = 'state/root_watch_cpucache.json'
    cache = json.load(open(cp)) if os.path.exists(cp) else {}
    for key, c in sorted(cfg.items()):
        if a.host and c.get('host') != a.host:
            continue
        fam, rid = key.split()
        tp = 'state/tree_%s_%s.json' % (fam, rid)
        if not os.path.exists(tp):
            continue
        try:
            t = json.load(open(tp))
        except ValueError:
            continue
        N = t['nodes']; st = {}
        for n in N.values():
            st[n['status']] = st.get(n['status'], 0) + 1
        nopen = sum(st.get(s, 0) for s in OPEN); nclosed = sum(st.get(s, 0) for s in CLOSED_LEAF)
        fin = nclosed + st.get('split', 0)
        cpu_h = log_cpu_h(fam, rid, cache)
        h = hist.setdefault(key, dict(series=[], restarts=[], effort_flag=0.0))
        est = est_remaining(N)
        if h.get('series_v') != 2:          # 02.10. 16:00: Reihe neu (vorher CPU aus der Treiberbuchhaltung, ohne Schätzung)
            h['series'] = []; h['series_v'] = 2
        h['series'].append([round(now), round(cpu_h, 2), nopen, fin, len(N), round(est)])
        h['series'] = h['series'][-200:]
        alive = (fam, rid) in drivers
        mine = [x for x in steps.get(fam, []) if x[1] == rid or x[1].startswith(rid + '.')]
        report.append(dict(tree=key, alive=alive, nodes=len(N), open=nopen, closed_leaves=nclosed, cpu_h=round(cpu_h, 2), st=st, est=round(est),
                           steps=len(mine), longest=max((x[2] for x in mine), default=0)))
        if nopen == 0:
            problems.append(dict(key='closed:%s' % key, kind='closed', tree=key, msg='keine offenen Knoten mehr (%d Knoten, %.1f CPU-h)' % (len(N), cpu_h)))
            continue
        work = st.get('pending', 0) + st.get('running', 0) + sum(1 for n in N.values() if n['status'] == 'error' and n.get('retries', 0) < 2)
        # angehaltener Baum (Konfiguration "paused": true, seit 02.10. 23:50; Anlass: Versuch "Bänder zuerst" in S/bf mit
        # demselben Wurzelfall): weder neu starten noch ersetzen, nur berichten
        if c.get('paused'):
            continue
        # veralteter Treiber (Optionen weichen von der Konfiguration ab; Anlass 02.10. 14:00: f10_c2 r.2 lief noch mit dem
        # Treiber von 02:30, weil restart_some.sh eine falsche PID aus pids_trees.txt beendet hatte) -> ersetzen
        config_restart = False
        if alive and dargs.get((fam, rid)) != c['opts'] and not a.dry:
            pid = drivers[(fam, rid)]
            open('slots/GOV_FREEZE', 'w').close(); time.sleep(6)
            try:
                os.kill(pid, 15)
            except OSError:
                pass
            for _ in range(30):
                if not os.path.exists('/proc/%d' % pid):
                    break
                time.sleep(1)
            alive = False; config_restart = True
            actions.append('veralteter Treiber %s (PID %d, Optionen %s) beendet' % (key, pid, ' '.join(dargs.get((fam, rid)) or [])[:80]))
            h['restarts'] = [x for x in h['restarts'] if now - x < 6 * 3600]
        if not alive and work > 0:
            h['restarts'] = [x for x in h['restarts'] if now - x < 6 * 3600]
            # Schleifenschutz nur für abgestürzte Treiber; Ersatz wegen geänderter Konfiguration zählt nicht (seit 02.10. 16:45)
            if len(h['restarts']) >= 3 and not config_restart:
                problems.append(dict(key='restart_loop:%s:%d' % (key, int(now // 21600)), kind='restart_loop', tree=key,
                                     msg='Treiber 3x in 6 h neu gestartet und wieder tot'))
            elif not a.dry:
                lf = open('logs/treedrv_%s_%s.out' % (fam, rid[:40]), 'a')
                p = subprocess.Popen([PY, 'tools/tree_driver.py', fam, rid] + c['opts'], stdout=lf, stderr=subprocess.STDOUT,
                                     start_new_session=True, cwd=SDIR)
                lines = [l for l in open('pids_trees.txt').read().splitlines() if not l.endswith(' %s %s' % (fam, rid))] \
                    if os.path.exists('pids_trees.txt') else []
                lines.append('%d %s %s' % (p.pid, fam, rid))
                open('pids_trees.txt.tmp', 'w').write('\n'.join(lines) + '\n'); os.replace('pids_trees.txt.tmp', 'pids_trees.txt')
                if not config_restart:
                    h['restarts'].append(now)
                actions.append('Neustart %s (PID %d)%s' % (key, p.pid, ' (Konfiguration)' if config_restart else ''))
        for n in N.values():
            if n['status'] == 'error' and n.get('retries', 0) >= 2:
                problems.append(dict(key='error_final:%s:%s' % (fam, n['id']), kind='error_final', tree=key, node=n['id'],
                                     msg=(n.get('err') or '')[:300]))
            if n['status'] == 'residual':
                problems.append(dict(key='residual:%s:%s' % (fam, n['id']), kind='residual', tree=key, node=n['id'], msg='keine Teilung möglich'))
        for sc, nid, et, pid in mine:
            if et > LONG.get(sc, 3600):
                problems.append(dict(key='long_step:%s:%s:%s' % (sc, fam, nid), kind='long_step', tree=key, node=nid,
                                     msg='%s läuft seit %.1f h (PID %d)' % (sc, et / 3600.0, pid)))
        ser = h['series']
        old = [x for x in ser if now - x[0] >= 3 * 3600]
        if alive and old and old[-1][3] == fin and mine:
            problems.append(dict(key='stall:%s:%d' % (key, fin), kind='stall', tree=key, msg='seit >= 3 h kein Knoten fertig (%d fertig)' % fin))
        # Divergenz (seit 02.10. 16:00): Restschätzung in 4 h um mehr als 20 % gestiegen bei >= 8 CPU-h; steigende Zahl
        # offener Knoten allein ist kein Alarm (flache schwere Knoten zuerst -> mehr offene Kinder bei sinkender Schätzung)
        old4 = [x for x in ser if now - x[0] >= 4 * 3600]
        if old4 and est > 1.2 * old4[-1][5] + 5 and cpu_h - old4[-1][1] >= 8:
            problems.append(dict(key='diverging:%s:%d' % (key, int(now // 14400)), kind='diverging', tree=key,
                                 msg='Restschätzung %d -> %d Knoten in 4 h bei %.1f CPU-h (offen %d -> %d)' % (
                                     old4[-1][5], est, cpu_h - old4[-1][1], old4[-1][2], nopen)))
        lvl = int(cpu_h // eff_step)
        if lvl >= 1:
            problems.append(dict(key='effort:%s:%d' % (key, lvl), kind='effort', tree=key,
                                 msg='%.1f CPU-h, %d Knoten, %d offen, %d Blätter zu' % (cpu_h, len(N), nopen, nclosed)))
    if os.path.exists('slots/GOV_FREEZE') and not a.dry:       # nach Treiber-Ersatz: Einfrieren wieder aufheben
        time.sleep(15); os.remove('slots/GOV_FREEZE')
    m = mem_avail_gb()
    if m is not None and m < 4:
        problems.append(dict(key='memory:%d' % int(now // 1800), kind='memory', msg='MemAvailable %.1f GB' % m))
    ackp = 'state/root_watch_ack.json'
    ack = set(json.load(open(ackp))) if os.path.exists(ackp) else set()
    for p in problems:
        p['new'] = p['key'] not in ack
    out = dict(t=ts, host=a.host or os.uname().nodename, report=report, problems=problems, actions=actions)
    if not a.dry:
        json.dump(hist, open(hp + '.tmp', 'w')); os.replace(hp + '.tmp', hp)
        json.dump(cache, open(cp + '.tmp', 'w')); os.replace(cp + '.tmp', cp)
        json.dump(out, open('state/root_watch_problems.json.tmp', 'w'), indent=1); os.replace('state/root_watch_problems.json.tmp', 'state/root_watch_problems.json')
        with open('logs/root_watch.jsonl', 'a') as fh:
            fh.write(json.dumps(dict(t=ts, actions=actions, new=[p['key'] for p in problems if p['new']])) + '\n')
    for r in report:
        print('%-14s %s Knoten %4d offen %3d zu %4d CPU-h %6.2f Schritte %d (längster %.1f h)' % (
            r['tree'], 'lebt' if r['alive'] else 'TOT ', r['nodes'], r['open'], r['closed_leaves'], r['cpu_h'], r['steps'], r['longest'] / 3600.0))
    for x in actions:
        print('AKTION', x)
    for p in problems:
        print('%s %-12s %s %s' % ('NEU' if p['new'] else 'alt', p['kind'], p.get('tree', ''), p['msg']))


if __name__ == '__main__':
    main()
