"""Baumtreiber mit Regel-CG für einen Wurzelfall (F/schranke, 01.10.2026).  Rechnungen NUMERISCH; Blätter werden
getrennt exakt geprüft (auto_cert2.sh), die Baumstruktur mit tbnb_certify.replay (tools/tree_certify.py).

usage: source env.sh; python3 tools/tree_driver.py FAM RID [--par P] [--root_rounds 10] [--node_rounds 3]
                                                        [--root_gain 0.015] [--node_gain 0.01] [--max_nodes 400]
                                                        [--rss_gb 8] [--slots N]
Ablauf je Knoten (Produktionsregeln wie tbnb._evaluate, nur die Spaltengenerierung ist Regel-CG):
  Vorprüfung (node_ops prep): 'empty' -> Blatt (exakt prüfbar); Quadrant-Reduktion 'q' -> ein Kind; sonst LP.
  LP: Wurzel = vorhandener Zustand s0 (Rekonstruktion) oder fresh_root (Basis-LP); sonst node_init (I0) mit den aktiven
      Punkt- und Regel-Bahnen und den Zeilen des nächsten Vorfahren mit LP.  Danach Regel-CG-Runden (rulecg.py, PR)
      bis zum Ausschluss, höchstens root_rounds (Standard 10, bis 02.10. 00:10: 6) bzw. node_rounds, Abbruch wenn eine Runde (ab Runde 2 an der Wurzel,
      ab Runde 1 sonst) weniger als root_gain bzw. node_gain bringt.
  Nicht ausgeschlossen: Teilung nach node_ops children (annulus / degenerate / stagnant / choose_split_tied).
Vorhandene Zustände (state/<FAM>_<NID>_{s0,I0,PRk}.pkl) werden übernommen (Fortsetzung, auch nach Abbruch).
Gleichzeitigkeit: bis zu P Knoten je Baum; jeder Rechenschritt belegt einen Platz des Rechners (Dateisperren
$S/slots/slot_XX.lock, Anzahl aus $S/slots/NSLOTS oder --slots), damit sich alle Treiber eines Rechners die Kerne teilen.
Zustand des Baums: state/tree_<FAM>_<RID>.json (atomar geschrieben).  Stopp: Datei $S/STOP_TREES (laufende Schritte
rechnen zu Ende).
"""
import os, sys, json, time, subprocess, threading, fcntl, random, argparse, hashlib
from concurrent.futures import ThreadPoolExecutor, FIRST_COMPLETED, wait
SDIR = os.environ['S']; PY = os.environ['PY']
TIMEF = ['/usr/bin/time', '-l'] if sys.platform == 'darwin' else ['/usr/bin/time', '-v']


class Stop(Exception):
    pass


def nslots(default):
    try:
        return max(1, int(open(os.path.join(SDIR, 'slots', 'NSLOTS')).read().strip()))
    except (OSError, ValueError):
        return default


PRIO = 0           # Anzahl reservierter Plätze, die dieser Treiber zuerst probiert (--prio; Wurzelfälle vor Burns-Geschwistern)
URGENT = 0         # eigene Dringlichkeitsplätze slots/urgent_<FAM>_<RID>_XX.lock (--urgent; außerhalb der Fenster)
TREE_TAG = ''


def nprio():
    """Prio-Plätze: Treiber mit --prio lesen die Zahl aus slots/NPRIO (Platzregler tools/slot_gov.py), sonst --prio"""
    if PRIO <= 0:
        return 0
    try:
        return max(0, int(open(os.path.join(SDIR, 'slots', 'NPRIO')).read().strip()))
    except (OSError, ValueError):
        return PRIO


def acquire_slot(default):
    d = os.path.join(SDIR, 'slots'); os.makedirs(d, exist_ok=True)
    while True:
        if os.path.exists(os.path.join(SDIR, 'STOP_TREES')):
            raise Stop()
        for i in range(URGENT):                      # je Baum eigene Dringlichkeitsplätze (seit 02.10. 16:45)
            fh = open(os.path.join(d, 'urgent_%s_%02d.lock' % (TREE_TAG, i)), 'w')
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fh
            except BlockingIOError:
                fh.close()
        P = nprio()
        for i in random.sample(range(P), P):
            fh = open(os.path.join(d, 'prio_%02d.lock' % i), 'w')
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fh
            except BlockingIOError:
                fh.close()
        n = nslots(default)
        for i in random.sample(range(n), n):
            fh = open(os.path.join(d, 'slot_%02d.lock' % i), 'w')
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fh
            except BlockingIOError:
                fh.close()
        if os.path.exists(os.path.join(SDIR, 'STOP_TREES')):
            raise Stop()
        time.sleep(4 + 4 * random.random())


def result_of(log):
    try:
        for line in open(log):
            if line.startswith('RESULT '):
                return json.loads(line[7:])
    except (OSError, ValueError):
        pass
    return None


def hist_of(path):
    import pickle
    try:
        st = pickle.load(open(path, 'rb'))
    except Exception:
        return None
    h = st.get('hist') or []
    if h:
        return h[-1]
    m = st.get('meta', {})
    if m.get('M') is not None:
        return dict(status='not_excluded', M=m['M'], gap=m.get('gap'), need=m.get('need'), cpu=m.get('cpu'))
    return None


class Tree:
    def __init__(self, a):
        self.a = a; self.fam = a.fam; self.rid = a.rid
        self.path = os.path.join(SDIR, 'state', 'tree_%s_%s.json' % (a.fam, a.rid))
        self.lock = threading.Lock()
        self.logf = open(os.path.join(SDIR, 'logs', 'tree_%s_%s.log' % (a.fam, a.rid)), 'a')
        if os.path.exists(self.path):
            self.t = json.load(open(self.path))
            for n in self.t['nodes'].values():
                if n['status'] == 'running':
                    n['status'] = 'pending'
                elif n['status'] == 'error' and n.get('retries', 0) < 2:     # Fehler beim Neustart erneut versuchen
                    n['retries'] = n.get('retries', 0) + 1; n['last_err'] = n.pop('err', None); n['status'] = 'pending'
        else:
            self.t = dict(fam=a.fam, root=a.rid, created=time.strftime('%Y-%m-%dT%H:%M:%S%z'), nodes={})
        self.t['host'] = os.uname().nodename
        self.t['params'] = dict(root_rounds=a.root_rounds, node_rounds=a.node_rounds, root_gain=a.root_gain, node_gain=a.node_gain,
                                max_nodes=a.max_nodes, par=a.par, node_maxgap=a.node_maxgap, shallow_first=a.shallow_first,
                                adaptive=a.adaptive, carve=a.carve, warm=a.warm, prefer=a.prefer, tilt_first=a.tilt_first, band_fast=a.band_fast,
                                grid=a.grid, sib_warm=a.sib_warm)

    def log(self, msg):
        with self.lock:
            self.logf.write('%s %s\n' % (time.strftime('%H:%M:%S'), msg)); self.logf.flush()

    def save(self):
        with self.lock:
            self.t['updated'] = time.strftime('%Y-%m-%dT%H:%M:%S%z')
            for _ in range(20):          # Knoten-Dicts ändern sich in Arbeits-Threads: bei Wettlauf erneut serialisieren
                try:
                    s = json.dumps(self.t, indent=0, default=str)
                    break
                except RuntimeError:
                    time.sleep(0.05)
            tmp = self.path + '.tmp'
            with open(tmp, 'w') as fh:
                fh.write(s)
            os.replace(tmp, self.path)

    def node(self, nid):
        return self.t['nodes'][nid]

    def add(self, nd):
        with self.lock:
            self.t['nodes'][nd['id']] = nd


def step_key(cmd):
    """knotengenauer Schlüssel eines Rechenschritts: Skript + identifizierende Argumente (Basisnamen)"""
    sc = os.path.basename(cmd[1]); a = cmd[2:]
    if sc == 'node_init.py':
        return [sc, '--id', a[a.index('--id') + 1], a[a.index('--fam') + 1]]
    if sc == 'fresh_root.py':
        return [sc, a[0], a[1]]
    if sc in ('burns_leaf.py', 'census_node.py'):
        return [sc, '--id', a[a.index('--id') + 1], a[a.index('--fam') + 1]]
    if sc in ('rulecg.py', 'renorm.py'):
        return [sc] + [os.path.basename(x) for x in a[:2 if sc == 'rulecg.py' else 1]]
    return [sc] + [os.path.basename(x) if '/' in x else x for x in a[:2]]


def inflight(cmd):
    """läuft derselbe Schritt schon (verwaister Prozess eines beendeten Treibers oder ein Warteschlangen-Job mit relativen
    Pfaden)?  Vergleich über den knotengenauen Schlüssel (step_key): alle Schlüsselwörter müssen in der Prozesszeile stehen."""
    toks = step_key(cmd)
    ps = ['ps', '-Ao', 'args'] if sys.platform == 'darwin' else ['ps', '-eo', 'args']
    out = subprocess.run(ps, capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.startswith(('/usr/bin/time', 'nice', 'bash', '/bin/')) or 'tree_driver.py' in line:
            continue
        words = [os.path.basename(w) if '/' in w else w for w in line.split()]
        if all(t in words for t in toks):
            return True
    return False


def run_step(tr, cmd, log, env=None):
    if inflight(cmd):                     # nie doppelt rechnen: auf den laufenden Schritt warten, dann sein Log lesen
        tr.log('warte auf laufenden Schritt: %s' % ' '.join(step_key(cmd)))
        while inflight(cmd):
            time.sleep(30)
        rec = result_of(log)
        if rec is not None:
            return rec
        tr.log('Schritt ohne Ergebnis im Log, rechne selbst: %s' % ' '.join(step_key(cmd)))
    fh = acquire_slot(tr.a.slots)
    try:
        with open(log, 'w') as lf:
            subprocess.run(['nice', '-n', os.environ.get('NICE', '5')] + TIMEF + cmd, stdout=lf, stderr=subprocess.STDOUT, env=env)
    finally:
        fh.close()
    rec = result_of(log)
    if rec is not None and rec.get('cpu'):
        with tr.lock:                     # CPU-Buchhaltung des Baums (für --max_cpu_h)
            tr.t['cpu_s'] = tr.t.get('cpu_s', 0.0) + float(rec['cpu'])
    return rec


def watchdog_hit(log):
    try:
        return 'WATCHDOG' in open(log).read()
    except OSError:
        return False


def state_path(fam, nid, tag):
    return os.path.join(SDIR, 'state', '%s_%s_%s.pkl' % (fam, nid, tag))


def sibling_state(tr, nd, maxd=4):
    """I0-Zustand eines schon ausgewerteten Knotens mit kleinstem Zähl-Abstand der Klassen (Box, Kettenbereich, Anzahl)"""
    def cnt(cl):
        d = {}
        for c in cl:
            k = (tuple(str(x) for x in c['box']), int(c['k0']), int(c['k1']))
            d[k] = d.get(k, 0) + int(c['n'])
        return d
    me = cnt(nd['classes']); best = None
    with tr.lock:
        cands = [n for n in tr.t['nodes'].values() if n['id'] != nd['id'] and n.get('steps') and n['steps'][0].get('tag') == 'I0']
    for n in cands:
        p = state_path(tr.fam, n['id'], 'I0')
        if not os.path.exists(p):
            continue
        o = cnt(n['classes'])
        d = sum(abs(me.get(k, 0) - o.get(k, 0)) for k in set(me) | set(o))
        if d <= maxd and (best is None or d < best[0]):
            best = (d, p)
    return best[1] if best else None


def lp_step(tr, nd):
    """s0 (Wurzel) bzw. I0 (sonst).  Rückgabe (tag, rec) oder Ausnahme."""
    fam, nid = tr.fam, nd['id']
    if nd['depth'] == 1:
        p = state_path(fam, nid, 's0')
        if not os.path.exists(p):
            log = os.path.join(SDIR, 'logs', 'restore_%s_%s.log' % (fam, nid))
            rss = tr.a.rss_gb
            rec = run_step(tr, [PY, 'tools/fresh_root.py', fam, nid, '--rss_gb', str(rss)], log)
            if rec is None and watchdog_hit(log):
                rec = run_step(tr, [PY, 'tools/fresh_root.py', fam, nid, '--rss_gb', str(rss * 1.5)], log)
            if rec is None:
                raise RuntimeError('fresh_root ohne Ergebnis: ' + log)
        return 's0', hist_of(p)
    p = state_path(fam, nid, 'I0')
    if not os.path.exists(p):
        cf = os.path.join(SDIR, 'state', 'cls_%s_%s.json' % (fam, nid))
        json.dump(nd['classes'], open(cf, 'w'))
        log = os.path.join(SDIR, 'logs', 'child_%s_%s_I0.log' % (fam, nid))
        src = nd['src_state']; extra = []
        if tr.a.sib_warm:
            # Geschwister-Warmstart (03.10. 00:40; Probe RM_A_i36: 197 statt 258 CPU-s): fertiger I0-Zustand des Knotens mit
            # dem kleinsten Zähl-Abstand der Klassen (≤ 4) als Quelle, alle seine Spalten (--all = Spalten der Wurzel)
            s2 = sibling_state(tr, nd)
            if s2:
                src = s2; extra = ['--all']
        cmd = [PY, 'tools/node_init.py', '--fam', fam, '--id', nid, '--classes', cf, '--from', src] + extra
        if tr.a.warm != 'all':
            cmd += ['--warm', tr.a.warm]
        rec = run_step(tr, cmd + ['--rss_gb', str(tr.a.rss_gb)], log)
        if rec is None and watchdog_hit(log):
            rec = run_step(tr, cmd + ['--rss_gb', str(tr.a.rss_gb * 1.5)], log)
        if rec is None:
            raise RuntimeError('node_init ohne Ergebnis: ' + log)
    return 'I0', hist_of(p)


def rounds(tr, nd, tag0, rec0):
    fam, nid = tr.fam, nd['id']
    root = nd['depth'] == 1
    R = tr.a.root_rounds if root else tr.a.node_rounds
    gmin = tr.a.root_gain if root else tr.a.node_gain
    minr = 2 if root else 1
    prev = state_path(fam, nid, tag0); prev_gap = rec0.get('gap'); last = (tag0, rec0)
    if rec0.get('status') == 'excluded':
        return last
    # seit 02.10. ≈ 10:25: Kindknoten mit Startlücke >= NODE_MAXGAP sofort teilen (Auswertung aller Kindknoten: ab 0,05
    # schlossen Runden 4 von 83 Knoten bei im Mittel 1,8 Runden); Wurzeln unverändert
    # seit 02.10. ≈ 12:10: Schwelle 0,15 (--node_maxgap); Auswertung aller 16 Wurzelbäume: bei Startlücke 0,05-0,15
    # brachten Runden im Mittel 0,02 (erste Runde 0,011), mehrere Knoten schlossen; eine Teilungsebene bringt nur ≈ 0,007
    if not root and rec0.get('gap') is not None and rec0['gap'] >= tr.a.node_maxgap:
        return last
    # --band_fast (02.10. 22:15): mischt eine Klasse noch über eine Bandgrenze (tilt_first würde teilen), sofort teilen
    # statt Runden; Befund: schmale Band-Profile um Beinahe-Familien schließt das LP schon bei I0 (RESULT §9.5)
    # BF_MINGAP (03.10. 00:58): fast geschlossene Knoten (Lücke < BF_MINGAP) zuerst mit Runden schließen statt teilen; Anlass
    # f9_c4 r.0.0.3 in bf2: Lücke +0,0047, Band-Schnell -> Ringteilung in 9 Kinder statt einer Runde (Gewinn ≈ 0,006)
    if tr.a.band_fast and not root and rec0.get('status') != 'excluded' and \
            (rec0.get('gap') is None or rec0['gap'] >= float(os.environ.get('BF_MINGAP', '0'))):
        tc = node_ops(tr, ['tiltcheck', '--fam', fam, '--id', nid, '--state', prev])
        if tc.get('tilt'):
            tr.log('%s Band-Schnell: Mischung über Bandgrenze %s -> teilen ohne Runden (Lücke %+.4f)' % (nid, tc['tilt'], rec0.get('gap') or 0))
            return last
    for r in range(1, R + 1):
        tag = 'PR%d' % r; out = state_path(fam, nid, tag)
        r_cpu = None
        if not os.path.exists(out):
            log = os.path.join(SDIR, 'logs', 'round_%s_%s_%s.log' % (fam, nid, tag))
            # 05.10. 03:00 (Übernahme): Runden so stark wie in den Wurzelketten, die f10_c2/f11_c2/f9_c3 r.0 geschlossen haben
            # (tmp/rr_lib/run.sh): eigene Bepreisung TREE_NPTS/TREE_NRULES (800/800 statt 300/300) und Import-Kappen nach der Lücke
            # des Eingangs (> 0,01: 8 000/6 000, sonst 3 000/2 000).  Stärkere Runden -> weniger Teilungen, Blätter und Blattprüfungen
            renv = dict(os.environ)
            if os.environ.get('TREE_ADAPT_CAPS', '1') == '1':
                far = prev_gap is not None and prev_gap > float(os.environ.get('CAPS_GAP', '0.01'))
                renv['PR_NPTS_KEEP'] = os.environ.get('CAPS_FAR_P', '8000') if far else os.environ.get('CAPS_NEAR_P', '3000')
                renv['PR_NRULES_KEEP'] = os.environ.get('CAPS_FAR_R', '6000') if far else os.environ.get('CAPS_NEAR_R', '2000')
            cmd = [PY, 'tools/rulecg.py', prev, tag, '--variant', 'PR', '--npts', os.environ.get('TREE_NPTS', '800'), '--nrules',
                   os.environ.get('TREE_NRULES', '800'), '--tbudget', os.environ.get('TREE_ROUND_TBUDGET', '7200')]
            rec = run_step(tr, cmd + ['--rss_gb', str(tr.a.rss_gb)], log, env=renv)
            if rec is None and watchdog_hit(log):
                rec = run_step(tr, cmd + ['--rss_gb', str(tr.a.rss_gb * 1.5)], log, env=renv)
            if rec is None or not os.path.exists(out):
                raise RuntimeError('rulecg ohne Ergebnis: ' + log)
            r_cpu = rec.get('cpu')
        rec = hist_of(out)
        nd['steps'].append(dict(tag=tag, status=rec.get('status'), M=rec.get('M'), gap=rec.get('gap')))
        tr.save()
        last = (tag, rec)
        if rec.get('status') == 'excluded':
            break
        if r < R and os.path.exists(state_path(fam, nid, 'PR%d' % (r + 1))):
            prev, prev_gap = out, rec.get('gap')        # schon gerechnete spätere Runde: weiterverwenden (seit 02.10. 20:19)
            continue
        gain = (prev_gap - rec['gap']) if (prev_gap is not None and rec.get('gap') is not None) else None
        prev, prev_gap = out, rec.get('gap')
        # 04.10. 22:10 (Übernahme): Lücke schon unter 0, aber nicht ausgeschlossen (True-Check knapp verfehlt) -> weitere Runde
        # statt Teilung; neue Spalten senken M meist weiter (Anlass f9_c3 r.1.5.3.3 PR5: M = need - 0,0018, Überschuss pendelt
        # um 0; bisher endete worth_round bei Lücke <= 0 und der Knoten wurde geteilt).  Höchstens NEG_ROUNDS (2) solche Runden
        # in Folge; |Lücke| < NEG_MIN (1e-4) bleibt beim alten Weg (entartet).  Gültigkeit unberührt (Ausschluss nur über
        # true_check und die exakte Prüfung).
        # 04.10. 23:00 (Übernahme): exakt entartete Runde (|Lücke| < SAT_TOL, nicht ausgeschlossen) -> keine weitere Runde,
        # weiter mit der Teilung (node_ops: entartet -> geometrisch).  Anlass f9_c4 r.0.5.3.0.1: Lücke 3e-13 nach PR1 galt als
        # „fast zu“ und bekam eine zweite Runde, M blieb bei need.
        if rec.get('gap') is not None and abs(rec['gap']) < float(os.environ.get('SAT_TOL', '1e-6')):
            tr.log('%s Runde %s exakt entartet (Lücke %+.1e): keine weitere Runde' % (nid, tag, rec['gap']))
            break
        neg_min = float(os.environ.get('NEG_MIN', '1e-4')); neg_r = int(os.environ.get('NEG_ROUNDS', '2'))
        if not root and rec.get('gap') is not None and rec['gap'] < -neg_min and r < R:
            nneg = 0
            for s_ in reversed(nd['steps']):
                if str(s_.get('tag', '')).startswith('PR') and s_.get('gap') is not None and s_['gap'] < -neg_min:
                    nneg += 1
                else:
                    break
            if nneg <= neg_r:
                tr.log('%s Lücke %+.4f < 0 ohne Ausschluss: weitere Runde statt Teilung (%d/%d)' % (nid, rec['gap'], nneg, neg_r))
                continue
        # weiter, solange eine Runde genug bringt oder die Restlücke kleiner als das 1,5-Fache des letzten Gewinns ist
        # (bei geometrischer Abnahme schließt der Knoten dann voraussichtlich in 1-2 Runden; seit 02.10. 01:15)
        close = gain is not None and gain > 0 and rec.get('gap') is not None and 0 < rec['gap'] < 1.5 * gain
        # 05.10. 03:00: knapp vor der Grenze (Lücke < NEAR_GAP 0,005) weiter runden, solange eine Runde noch > 0,0005 bringt; eine
        # Teilung erzeugt dort 5-7 Kinder mit je Start-LP und Blattprüfung (10-20 CPU-min je Blatt)
        close = close or (gain is not None and gain > float(os.environ.get('NEAR_MINGAIN', '0.0005')) and rec.get('gap') is not None
                          and 0 < rec['gap'] < float(os.environ.get('NEAR_GAP', '0.005')))
        if r >= minr and gain is not None and not close:
            if root or not tr.a.adaptive:
                if gain < gmin:
                    break
            elif not worth_round(rec.get('gap'), gain, r_cpu):
                break
        # --tilt_first (02.10. 18:14): Stillstand (zwei Runden in Folge < STALL_GAIN bei Lücke >= STALL_GAP) -> teilen statt
        # weiterer Runden; die Teilung wählt dann tilt_first (Neigung der stärksten Mischungsklasse)
        if tr.a.tilt_first and not root and r >= 2 and gain is not None and rec.get('gap') is not None \
                and rec['gap'] >= float(os.environ.get('STALL_GAP', '0.05')):
            gains = [nd['steps'][j - 1]['gap'] - nd['steps'][j]['gap'] for j in range(len(nd['steps']) - 2, len(nd['steps']))
                     if j >= 1 and nd['steps'][j].get('gap') is not None and nd['steps'][j - 1].get('gap') is not None]
            if len(gains) == 2 and max(gains) < float(os.environ.get('STALL_GAIN', '0.004')):
                tr.log('%s Stillstand (Gewinne %.4f, %.4f bei Lücke %+.4f): teilen statt weiterer Runden' % (nid, gains[0], gains[1], rec['gap']))
                break
    return last


def worth_round(gap, gain, cpu_s):
    """Kindknoten (--adaptive, seit 02.10. ≈ 12:20): weitere Runde, wenn die erwartete Einsparung an Knoten ihre Kosten
    übersteigt.  Modell aus 89 vollständig aufgelösten Teilbäumen der 16 Wurzelbäume (NUMERISCH): Teilbaumgröße
    S(g) = exp(1,52 + 42,3 g); nächste Runde bringt erwartet 0,6 x den letzten Gewinn; Kosten in Knoten-Äquivalenten
    (ein Knoten ≈ 10 CPU-min) = CPU der letzten Runde / 600 s, mindestens 0,5 (unbekannt: 1)."""
    import math
    if gap is None or gain is None or gain <= 0 or gap <= 0:
        return False
    a, b = float(os.environ.get('SFIT_A', '1.52')), float(os.environ.get('SFIT_B', '42.3'))
    S = math.exp(a + b * gap)
    save = S * (1.0 - math.exp(-b * 0.6 * gain))
    # 05.10. 03:00: Knoten-Äquivalent NODE_S (1 500 s = Start-LP ~10 min + Blattprüfung 10-20 min; vorher 600 s ohne Prüfung)
    cost = max(0.2, cpu_s / float(os.environ.get('NODE_S', '1500'))) if cpu_s else 0.5
    return save >= cost


def node_ops(tr, args):
    cmd = [PY, 'tools/node_ops.py'] + args
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError('node_ops: ' + r.stderr[-400:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def materialize(tr, p, parent, src_state, parent_M, depth, extra=None):
    """Knoten aus einer prep-Antwort anlegen (rekursiv für Quadrant-Reduktionen); extra: Zusatzfelder der auszuwertenden
    Knoten (Band-Gitter: grid=True)"""
    nid = p['id']
    nd = dict(id=nid, parent=parent, depth=depth, classes=p['classes'], kind=p['kind'], src_state=src_state, parent_M=parent_M,
              steps=[], status='pending')
    if extra and p['kind'] == 'eval':
        nd.update(extra)
    # vorhandene Auswertung (z. B. Tiefen-Test ohne Quadrant-Reduktion) hat Vorrang vor 'reduce'
    if p['kind'] == 'reduce' and any(os.path.exists(state_path(tr.fam, nid, t)) for t in ('I0', 's0')):
        nd['kind'] = 'eval'
    if nd['kind'] == 'empty':
        nd['status'] = 'empty'
    elif nd['kind'] == 'reduce':
        nd['status'] = 'split'; nd['split'] = p['split']; nd['why'] = 'quadrant'; nd['children'] = [p['child']['id']]
    tr.add(nd)
    if nd['kind'] == 'reduce':
        materialize(tr, p['child'], nid, src_state, parent_M, depth + 1, extra)


def grid_step(tr, nd, src, pM):
    """--grid (02.10. 23:55, "Bänder zuerst"): Knoten ohne LP an der ersten Klasse teilen, deren Neigungsintervall einen
    Gitterschnitt enthält (gewöhnliche gebundene Neigungsteilung (i, 't', k), Kinder tbnb.split_children_tied); die Kinder
    erben die Markierung, Quelle src und parent_M.  Liegt keine Klasse mehr über einem Schnitt, wird die Markierung entfernt
    und der Knoten normal ausgewertet (Rückgabe False).  Befund: Profilkinder mit allen Klassen gleichzeitig in einem Band
    schließen oft schon bei I0, Teilungen einer einzelnen Klasse kaum (RESULT §9.5, 23:42)."""
    import math
    # Schnitte: '20' (alle Klassen) oder klassenabhängig 'mid:11.8:36,int:36,hug:11.8' (Präfix des Klassennamens; seit 02.10. 23:58)
    spec = []
    for part in [x for x in tr.a.grid.split(',') if x]:
        f = part.split(':')
        if len(f) == 1:
            spec.append(('', [float(f[0])]))
        else:
            spec.append((f[0], [float(v) for v in f[1:]]))
    skip = [x for x in os.environ.get('GRID_SKIP', 'corner').split(',') if x]      # Eckklassen: LP-Minima bandunabhängig
    spl = None
    for i, c in enumerate(nd['classes']):
        nm = str(c.get('name', ''))
        if c['n'] < 1 or any(nm.startswith(x) for x in skip):
            continue
        for pre, degs in spec:
            if pre and not nm.startswith(pre):
                continue
            for d in degs:
                k = int(math.tan(math.radians(d) / 2) * 6000)
                if c['k0'] < k < c['k1']:
                    spl = [i, 't', k]; break
            if spl:
                break
        if spl:
            break
    if spl is None:
        nd.pop('grid', None)
        return False
    nid = nd['id']
    cf = os.path.join(SDIR, 'state', 'cls_%s_%s.json' % (tr.fam, nid))
    json.dump(nd['classes'], open(cf, 'w'))
    ch = node_ops(tr, ['children_split', '--fam', tr.fam, '--id', nid, '--classes', cf, '--split', json.dumps(spl), '--why', 'grid'])
    nd['split'] = ch['split']; nd['why'] = 'grid'; nd['children'] = [c['id'] for c in ch['children']]
    nd['grid_src'] = src
    for c in ch['children']:
        materialize(tr, c, nid, src, pM, nd['depth'] + 1, dict(grid=True))
    nd['status'] = 'split'
    tr.log('%s Band-Gitter %s -> %d Kinder' % (nid, ch['split'], len(ch['children'])))
    return True


def renorm_step(tr, nd, tag0, rec0):
    """SAT_FIX (Vorlage v4 sat_renorm): exakt entarteter, nicht ausgeschlossener Knoten (|M - need| < SAT_TOL = 1e-6)
    -> zweites LP, normiert auf die größte Klasse außerhalb der gesättigten Gruppe (tools/renorm.py).  Übernommen nur
    bei used == 'lp'; sonst bleibt der alte Zustand.  Rückgabe (tag, rec).  Nicht entartete Knoten: unverändert."""
    if os.environ.get('SAT_FIX', '1') != '1' or rec0.get('status') == 'excluded':
        return tag0, rec0
    M, gap = rec0.get('M'), rec0.get('gap')
    if M is None or gap is None or abs(gap) >= float(os.environ.get('SAT_TOL', '1e-6')):
        return tag0, rec0
    fam, nid = tr.fam, nd['id']
    out = state_path(fam, nid, 'N0'); log = os.path.join(SDIR, 'logs', 'renorm_%s_%s.log' % (fam, nid))
    if not os.path.exists(out):
        rec = run_step(tr, [PY, 'tools/renorm.py', state_path(fam, nid, tag0), '--rss_gb', str(tr.a.rss_gb)], log)
    else:
        rec = result_of(log) or dict(renorm=(hist_of(out) or {}).get('renorm'))
    info = (rec or {}).get('renorm') or dict(used='error', err='renorm ohne Ergebnis')
    nd['renorm'] = info
    tr.log('%s entartet unter %s (M=%.6f need=%s): Umnormierung %s%s' % (
        nid, info.get('cls0'), M, info.get('need0'), info.get('used'),
        (' auf %s (n=%s), Lücke %+.4f' % (info.get('cls'), info.get('need'), info.get('gap'))) if info.get('used') == 'lp' else ''))
    if info.get('used') == 'lp' and os.path.exists(out):
        return 'N0', hist_of(out)
    return tag0, rec0


def burns_branch(fam, nid):
    """Knoten in den Burns-Ästen f10_c4 r.0.4, f11_c3 r.1, f11_c3 r.2"""
    if fam == 'f10_c4':
        return nid == 'r.0.4' or nid.startswith('r.0.4.')
    if fam == 'f11_c3':
        return nid.split('.')[1] in ('1', '2')
    return False


def burns_step(tr, nd):
    """Stufe 2: SEMI-Burns gebunden -> g10 (tools/burns_leaf.py, mit unabhängiger Prüfung) vor dem LP.  Rückgabe
    'leaf' (Blatt), 'near' (Gate bestanden, Blatt gescheitert, Familienmitglied im Knoten) oder None (normal weiter)."""
    fam, nid = tr.fam, nd['id']
    cf = os.path.join(SDIR, 'state', 'cls_%s_%s.json' % (fam, nid))
    json.dump(nd['classes'], open(cf, 'w'))
    log = os.path.join(SDIR, 'logs', 'burnsleaf_%s_%s.log' % (fam, nid))
    rec = result_of(log) if os.path.exists(log) else None
    if rec is None:
        rec = run_step(tr, [PY, 'tools/burns_leaf.py', '--fam', fam, '--id', nid, '--classes', cf], log)
    if rec is None:
        return None
    nd['burns'] = {k: rec.get(k) for k in ('status', 'gate_classes', 'leaf', 'cert', 'node', 'cert_sha256', 'binding_sha256', 'check', 'cpu')}
    if rec.get('status') == 'excluded_semiburns_tied':
        return 'leaf'
    lf = rec.get('leaf') or {}
    if rec.get('status') in ('leaf_fail', 'check_fail') and ((lf.get('members_in_chart') or 0) + (lf.get('members_out_of_chart') or 0)) > 0:
        return 'near'
    return None


def member_step(tr, nd):
    """Burns-Äste: liegt ein Familienmitglied (L - T < CARVE_MAX, exakt bestätigt) im Knoten, das Fenster gezielt
    ausfräsen (tools/carve_step.py, Logik von sb3 e2e_tied.carve; jeder Schnitt eine gewöhnliche gebundene Teilung).
    Das Mitglied erbt nur das Fenster-Kind.  Rückgabe 'split' oder None."""
    fam, nid = tr.fam, nd['id']
    cf = os.path.join(SDIR, 'state', 'cls_%s_%s.json' % (fam, nid))
    json.dump(nd['classes'], open(cf, 'w'))
    conf = nd.get('member_conf')
    args = ['--classes', cf]
    if conf is None:
        log = os.path.join(SDIR, 'logs', 'census_%s_%s.log' % (fam, nid))
        rec = result_of(log) if os.path.exists(log) else None
        if rec is None:
            rec = run_step(tr, [PY, 'tools/census_node.py', '--fam', fam, '--id', nid, '--classes', cf, '--budget', os.environ.get('CENSUS_T', '25')], log)
        if rec is None:
            return None
        nd['census'] = {k: rec.get(k) for k in ('best_L', 'L_minus_T', 'exact_ok', 'census')}
        if not rec.get('exact_ok') or rec.get('L_minus_T') is None or rec['L_minus_T'] >= float(os.environ.get('CARVE_MAX', '0.03')):
            return None
        conf = os.path.join(SDIR, 'burns', 'tmp', 'census', '%s_%s.conf.json' % (fam, hashlib.sha256(nid.encode()).hexdigest()[:16]))
        args += ['--census', rec['census'], '--shadow', rec['shadow'], '--conf_out', conf]
    else:
        args += ['--conf', conf]
    r = subprocess.run([PY, 'tools/carve_step.py'] + args, capture_output=True, text=True)
    try:
        cs = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return None
    nd['carve'] = cs
    if cs.get('status') != 'carve':
        return None
    ch = node_ops(tr, ['children_split', '--fam', fam, '--id', nid, '--classes', cf, '--split', json.dumps(cs['split'])])
    nd['split'] = ch['split']; nd['why'] = 'carve'; nd['children'] = [c['id'] for c in ch['children']]
    src = nd.get('src_state')
    for j, c in enumerate(ch['children']):
        materialize(tr, c, nid, src, nd.get('parent_M'), nd['depth'] + 1)
        if j == cs['k']:
            tr.node(c['id'])['member_conf'] = conf
            if tr.node(c['id'])['kind'] == 'reduce':           # Quadrant-Reduktion: das Mitglied gilt für die Kette
                cc = tr.node(c['id'])
                while cc.get('children'):
                    cc = tr.node(cc['children'][0]); cc['member_conf'] = conf
    nd['status'] = 'split'
    tr.log('%s Mitglied L-T %s: Fenster-Schnitt %s, Fenster-Kind %d von %d' % (nid, (nd.get('census') or {}).get('L_minus_T'), cs['split'],
                                                                             cs['k'], len(ch['children'])))
    return 'split'


def process(tr, nid):
    nd = tr.node(nid)
    tr.log('%s start' % nid)
    t0 = time.time()
    if tr.a.burns and burns_branch(tr.fam, nid):
        b = burns_step(tr, nd)
        if b == 'leaf':
            nd['status'] = 'excluded_semiburns_tied'
            tr.log('%s SEMI/g10-Blatt (Prüfer PASS)' % nid)
            return
        if nd.get('src_state') is not None or nd['depth'] == 1:
            if member_step(tr, nd) == 'split':
                return
        if b == 'near':
            # Familienmitglied im Knoten: kein LP-Budget (keine Regel-CG-Runden), geometrisch weiter lokalisieren.  Ohne
            # Vorfahren-Zustand (Teilbaum-Wurzel) einmal das LP (s0) als Quelle für Zeilen und Bahnen der Kinder.
            src = nd.get('src_state')
            if src is None:
                tag0, rec0 = lp_step(tr, nd)
                src = state_path(tr.fam, nid, tag0)
                if rec0.get('status') == 'excluded':
                    nd['final_tag'] = tag0; nd['final_state'] = src; nd['status'] = 'excluded'
                    tr.log('%s excluded (%s)' % (nid, tag0)); return
            ch = node_ops(tr, ['geo', '--fam', tr.fam, '--id', nid, '--classes', os.path.join(SDIR, 'state', 'cls_%s_%s.json' % (tr.fam, nid))])
            if ch['split'] is not None:
                nd['split'] = ch['split']; nd['why'] = ch['why']; nd['children'] = [c['id'] for c in ch['children']]
                for c in ch['children']:
                    materialize(tr, c, nid, src, nd.get('parent_M'), nd['depth'] + 1)
                nd['status'] = 'split'
                tr.log('%s Mitglied im Knoten: geometrisch geteilt %s -> %d Kinder' % (nid, ch['split'], len(ch['children'])))
                return
    if tr.a.carve and nd.get('src_state') is not None and any(nid == q or nid.startswith(q + '.') for q in tr.a.carve.split(',')):
        # Pilot (02.10. ab 13:27): Fenster um ein Familienmitglied (e3-Zensus L - T < CARVE_MAX) ausfräsen, ohne SEMI/g10;
        # Anlass: verformte Burns-Konfiguration mit L - T = 0,028 in den harten Knoten von f10_c3 r.1/r.2 (RESULT §9.5)
        if member_step(tr, nd) == 'split':
            return
    if tr.a.grid and nd.get('grid') and nd['depth'] > 1:
        if grid_step(tr, nd, nd['src_state'], nd.get('parent_M')):
            return
    tag0, rec0 = lp_step(tr, nd)
    nd['steps'] = [dict(tag=tag0, status=rec0.get('status'), M=rec0.get('M'), gap=rec0.get('gap'))]
    tag0, rec0 = renorm_step(tr, nd, tag0, rec0)
    if tag0 == 'N0':
        nd['steps'].append(dict(tag='N0', status=rec0.get('status'), M=rec0.get('M'), gap=rec0.get('gap')))
    tag, rec = rounds(tr, nd, tag0, rec0)
    nd['final_tag'] = tag; nd['final_state'] = state_path(tr.fam, nid, tag)
    nd['M'] = rec.get('M'); nd['need'] = rec.get('need') or nd.get('need'); nd['gap'] = rec.get('gap')
    if rec.get('status') == 'excluded':
        nd['status'] = 'excluded'
        tr.log('%s excluded (%s, gap %+.4f)' % (nid, tag, rec.get('gap') or 0))
        return
    if len(tr.t['nodes']) >= tr.a.max_nodes:
        nd['status'] = 'open_budget'
        tr.log('%s offen: Knotenbudget %d erreicht' % (nid, tr.a.max_nodes))
        return
    if tr.a.grid and nd['depth'] == 1:
        # Band-Gitter an der Wurzel statt der Ringteilung (Kinder: alle Zählvektoren an den Gitterschnitten, Quelle = Wurzelzustand)
        if grid_step(tr, nd, nd['final_state'], nd.get('M')):
            return
    args = ['children', '--fam', tr.fam, '--id', nid, '--state', nd['final_state']]
    if nd.get('parent_M') is not None:
        args += ['--parent_M', repr(nd['parent_M'])]
    if (nd.get('renorm') or {}).get('used') == 'lp':
        args += ['--renormed']
    par = tr.t['nodes'].get(nd['parent']) or {}
    if par.get('norm_key'):
        args += ['--parent_key', par['norm_key']]
    if (par.get('renorm') or {}).get('used') == 'lp':
        args += ['--parent_renormed']
    if tr.a.tilt_first:
        args += ['--tilt_first']
    ch = node_ops(tr, args)
    nd['norm_key'] = ch.get('norm_key')
    if ch['split'] is None:
        nd['status'] = 'residual'
        tr.log('%s residual (keine Teilung möglich)' % nid)
        return
    nd['split'] = ch['split']; nd['why'] = ch['why']; nd['children'] = [c['id'] for c in ch['children']]
    for c in ch['children']:
        materialize(tr, c, nid, nd['final_state'], nd.get('M'), nd['depth'] + 1)
    nd['status'] = 'split'
    tr.log('%s split %s (%s) -> %d Kinder, gap %+.4f, %.0f s' % (nid, ch['split'], ch['why'], len(ch['children']), nd.get('gap') or 0,
                                                                 time.time() - t0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('fam'); ap.add_argument('rid')
    ap.add_argument('--par', type=int, default=4); ap.add_argument('--root_rounds', type=int, default=10)
    ap.add_argument('--node_rounds', type=int, default=3); ap.add_argument('--root_gain', type=float, default=0.015)
    ap.add_argument('--node_gain', type=float, default=0.01); ap.add_argument('--max_nodes', type=int, default=400)
    ap.add_argument('--rss_gb', type=float, default=8.0); ap.add_argument('--slots', type=int, default=4)
    ap.add_argument('--max_cpu_h', type=float, default=0.0, help='CPU-Budget des Baums (0 = ohne); danach keine neuen Knoten')
    ap.add_argument('--burns', action='store_true', help='Stufe 2: SEMI-Burns/g10 vor dem LP in den Burns-Ästen')
    ap.add_argument('--prio', type=int, default=0, help='reservierte Plätze slots/prio_XX.lock zuerst probieren')
    ap.add_argument('--node_maxgap', type=float, default=float(os.environ.get('NODE_MAXGAP', '0.15')),
                    help='Kindknoten mit Startlücke ab diesem Wert ohne Runden teilen')
    ap.add_argument('--shallow_first', type=int, default=0, help='Knoten bis zu dieser Tiefe vor den tieferen rechnen')
    ap.add_argument('--adaptive', action='store_true', help='Kindknoten: Rundenabbruch nach Kosten/Nutzen (worth_round) statt --node_gain')
    ap.add_argument('--carve', default='', help='Knoten-Präfixe (Komma), in denen um Familienmitglieder ausgefräst wird (Pilot)')
    ap.add_argument('--warm', choices=('all', 'support'), default='all', help='Warmzeilen für node_init (support: nur Stützzeilen)')
    ap.add_argument('--prefer', default='', help='Knoten-Präfixe (Komma), deren Knoten vor allen anderen gerechnet werden')
    ap.add_argument('--skip', default='', help='Knoten-Präfixe (Komma), deren Knoten nicht gestartet werden (05.10.: physisches Blatt in Arbeit)')
    ap.add_argument('--urgent', type=int, default=0, help='Dringlichkeitsplätze slots/urgent_XX.lock zuerst (außerhalb der Fenster)')
    ap.add_argument('--tilt_first', action='store_true', help='Teilung: Neigung der stärksten Mischungsklasse zuerst; Stillstand -> teilen')
    ap.add_argument('--band_fast', action='store_true', help='mit --tilt_first: solange eine Klasse über eine Bandgrenze mischt, ohne Runden teilen')
    ap.add_argument('--sib_warm', action='store_true', help='Start-LP mit dem I0-Zustand des nächsten schon ausgewerteten Knotens als Quelle')
    ap.add_argument('--grid', default='', help='Band-Gitter zuerst (Grad, z. B. 20): die Wurzel ohne LP-Teilung über alle Klassen an diesen '
                                             'Neigungsschnitten in Zählkinder zerlegen (seit 02.10. 23:55)')
    a = ap.parse_args()
    global PRIO, URGENT, TREE_TAG
    PRIO = max(0, a.prio); URGENT = max(0, a.urgent); TREE_TAG = '%s_%s' % (a.fam, a.rid)
    os.chdir(SDIR)
    lockf = open(os.path.join(SDIR, 'state', 'tree_%s_%s.lock' % (a.fam, a.rid)), 'w')
    fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)        # nie zwei Treiber an einem Baum
    tr = Tree(a)
    if a.rid not in tr.t['nodes']:
        rundir = os.path.join(SDIR, 'data', 'tbnb_' + a.fam)
        node = None
        for line in open(os.path.join(rundir, 'events_roots.jsonl')):
            d = json.loads(line)
            if d['kind'] == 'node' and d['node']['id'] == a.rid:
                node = d['node']
        assert node is not None, 'Wurzel fehlt in data/tbnb_%s/events_roots.jsonl' % a.fam
        cf = os.path.join(SDIR, 'state', 'cls_%s_%s.json' % (a.fam, a.rid))
        json.dump(node['classes'], open(cf, 'w'))
        p = node_ops(tr, ['prep', '--fam', a.fam, '--id', a.rid, '--classes', cf])
        materialize(tr, p, 'r', None, None, 1)
        tr.save()
    if a.max_cpu_h == 0 or tr.t.get('cpu_s', 0.0) < a.max_cpu_h * 3600.0:
        for n in tr.t['nodes'].values():          # Budget wieder offen: wegen Budget offene Knoten fortsetzen
            if n['status'] == 'open_budget':
                n['status'] = 'pending'
    tr.log('Treiber Start (par %d, Knoten %d%s)' % (a.par, len(tr.t['nodes']), ', Stufe 2 SEMI/g10' if a.burns else ''))
    running = {}
    with ThreadPoolExecutor(max_workers=a.par) as ex:
        while True:
            stop = os.path.exists(os.path.join(SDIR, 'STOP_TREES')) or \
                (a.max_cpu_h > 0 and tr.t.get('cpu_s', 0.0) / 3600.0 >= a.max_cpu_h)
            now = time.time()
            # Reihenfolge: tiefste zuerst; mit --shallow_first D vorher die Knoten bis Tiefe D (Restaufwand früh sichtbar)
            # --prefer P1,P2: Knoten unter diesen Präfixen vor allen anderen (Pilot-Teilbäume)
            D0 = a.shallow_first
            pref = [q for q in a.prefer.split(',') if q]

            def okey(n):
                if any(n['id'] == q or n['id'].startswith(q + '.') for q in pref):
                    return (-1, -n['depth'], n['id'])
                return (0, n['depth'], n['id']) if n['depth'] <= D0 else (1, -n['depth'], n['id'])
            skip = [q for q in a.skip.split(',') if q]
            pend = [] if stop else sorted((n for n in tr.t['nodes'].values() if n['status'] == 'pending' and n['kind'] == 'eval'
                                           and not any(n['id'] == q or n['id'].startswith(q + '.') for q in skip)
                                           and n.get('not_before', 0) <= now), key=okey)
            for n in pend:
                if len(running) >= a.par:
                    break
                n['status'] = 'running'
                running[ex.submit(process, tr, n['id'])] = n['id']
            tr.save()
            if not running:
                if stop or not any(n['status'] == 'pending' and n['kind'] == 'eval' for n in tr.t['nodes'].values()):
                    break
                time.sleep(30)                   # nur noch zurückgestellte Wiederholungen: warten
                continue
            done, _ = wait(list(running), return_when=FIRST_COMPLETED, timeout=60)
            for f in done:
                nid = running.pop(f)
                try:
                    f.result()
                except Stop:
                    tr.node(nid)['status'] = 'pending'
                except Exception as e:
                    nd = tr.node(nid)
                    tr.log('%s FEHLER %r' % (nid, e))
                    if nd.get('retries', 0) < 2:     # seit 02.10. ≈ 12:00: noch im Lauf wiederholen (nach 5 min)
                        nd['retries'] = nd.get('retries', 0) + 1; nd['last_err'] = repr(e)[:500]
                        nd['status'] = 'pending'; nd['not_before'] = time.time() + 300
                    else:
                        nd['status'] = 'error'; nd['err'] = repr(e)[:500]
                tr.save()
    if a.max_cpu_h > 0 and tr.t.get('cpu_s', 0.0) / 3600.0 >= a.max_cpu_h:
        for n in tr.t['nodes'].values():
            if n['status'] == 'pending':
                n['status'] = 'open_budget'
        tr.log('CPU-Budget %.2f h erreicht (%.2f h)' % (a.max_cpu_h, tr.t['cpu_s'] / 3600.0))
    st = {}
    for n in tr.t['nodes'].values():
        st[n['status']] = st.get(n['status'], 0) + 1
    tr.t['summary'] = st
    tr.save()
    tr.log('Treiber Ende %s' % json.dumps(st))
    print('TREE %s %s %s' % (a.fam, a.rid, json.dumps(st)), flush=True)


if __name__ == '__main__':
    main()
