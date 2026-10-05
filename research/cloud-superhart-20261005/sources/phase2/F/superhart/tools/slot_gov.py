"""Platzregler je Rechner (F/schranke, 02.10.2026): Wurzelbäume vor Burns-Bäumen, nie mehr Rechenschritte als Kerne.

usage: source env.sh; python3 tools/slot_gov.py --cap C [--nprio P] [--nslots G] [--min_gen M] [--mem_min 6] [--interval 5]
Ersetzt slot_ramp.py (vorher beenden: beide schreiben slots/NSLOTS).
Zählt die laufenden Rechenschritte: alle '/usr/bin/time ... tools/...'-Prozesse (Baumschritte, auch verwaiste nach
einem Treiber-Neustart) und alle Zertifikatsläufe 'bash tools/cert_batch.sh'.  Freie Kapazität b = C - laufend.
Steuerung über Fenster statt Festhalten (mit vielen wartenden Treiber-Threads verliert ein festhaltender Regler jeden
Wettlauf um frei werdende Sperren): Treiber probieren nur Sperren mit Index < NPRIO (prio_XX, nur Treiber mit --prio)
bzw. < NSLOTS (slot_XX, alle).  Der Regler prüft je Takt, welche Indizes frei sind, und setzt NPRIO/NSLOTS so, dass im
Fenster genau so viele freie Indizes liegen wie Schritte starten dürfen.  Belegte Indizes außerhalb des Fensters laufen
zu Ende und werden danach nicht wieder vergeben.  Überschreitung höchstens um die Schritte, die innerhalb eines Takts
enden und sofort ersetzt werden.
Vorrang: zuerst Prio (Wurzelbäume).  Blieb ein im letzten Takt angebotener Prio-Index unbenutzt (kein Bedarf), geht
der Rest an die allgemeinen Plätze; ein Prio-Index bleibt als Sonde offen.  --min_gen M: so viele allgemeine Plätze
werden vor den Prio-Plätzen bedient (Burns läuft langsam weiter).  Speicherschutz: MemAvailable < --mem_min GB -> b = 0.
Alte Treiber lesen NSLOTS als max(1, ...): bei gewünschtem Fenster 0 hält der Regler slot_00 selbst fest.
Feinsteuerung im Lauf: slots/GOV_CAP, slots/GOV_MINGEN; slots/GOV_FREEZE = keine neuen Schritte (vor Treiber-Neustarts,
sonst übernehmen die neuen Treiber sofort die Sperren der beendeten, deren Schritte verwaist weiterlaufen).  Protokoll logs/slot_gov.log.  Stopp: PID in slots/gov.pid beenden.
"""
import os, sys, time, fcntl, argparse, subprocess
SDIR = os.environ['S']
D = os.path.join(SDIR, 'slots')


def active():
    ps = ['ps', '-Ao', 'args='] if sys.platform == 'darwin' else ['ps', '-eo', 'args=']
    n = c = 0
    for line in subprocess.run(ps, capture_output=True, text=True).stdout.splitlines():
        w = line.split()
        if not w:
            continue
        if w[0] == '/usr/bin/time' and any(x.startswith('tools/') for x in w):
            n += 1
        elif w[0].endswith('bash') and len(w) > 1 and w[1] == 'tools/cert_batch.sh':
            c += 1
    return n, c


def mem_avail_gb():
    try:
        for line in open('/proc/meminfo'):
            if line.startswith('MemAvailable:'):
                return int(line.split()[1]) / 1048576.0
    except OSError:
        pass
    return None


def free_indices(prefix, n, own=None):
    """Indizes, deren Sperre gerade niemand hält (kurz probiert und sofort wieder gelöst); own: vom Regler gehaltene"""
    out = []
    for i in range(n):
        nm = '%s_%02d.lock' % (prefix, i)
        if own is not None and own.get(nm):
            out.append(i); continue
        fh = open(os.path.join(D, nm), 'w')
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            out.append(i)
        except BlockingIOError:
            pass
        finally:
            fh.close()
    return out


def window(free, k, n):
    """kleinstes Fenster [0, w), das genau k freie Indizes enthält (oder alle, wenn weniger frei sind)"""
    if k <= 0:
        return free[0] if free else n
    if k >= len(free):
        return n
    return free[k]


def readint(name, default):
    try:
        return int(open(os.path.join(D, name)).read().strip())
    except (OSError, ValueError):
        return default


def write(name, val):
    p = os.path.join(D, name); tmp = p + '.tmp'
    open(tmp, 'w').write('%d\n' % val); os.replace(tmp, p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cap', type=int, required=True); ap.add_argument('--nprio', type=int, default=30)
    ap.add_argument('--nslots', type=int, default=0, help='allgemeine Sperrdateien (Standard: cap)')
    ap.add_argument('--min_gen', type=int, default=0); ap.add_argument('--mem_min', type=float, default=6.0)
    ap.add_argument('--interval', type=float, default=5.0)
    a = ap.parse_args()
    os.makedirs(D, exist_ok=True)
    G = a.nslots or a.cap; P = a.nprio
    open(os.path.join(D, 'gov.pid'), 'w').write('%d\n' % os.getpid())
    log = open(os.path.join(SDIR, 'logs', 'slot_gov.log'), 'a')
    own = {}                       # 'slot_00.lock' -> Dateiobjekt, solange der Regler es hält
    prev_offer = set(); last = None
    while True:
        cap = readint('GOV_CAP', a.cap); min_gen = readint('GOV_MINGEN', a.min_gen)
        n, c = active()
        b = cap - n - c
        m = mem_avail_gb()
        if m is not None and m < a.mem_min:
            b = min(b, 0)
        fp = free_indices('prio', P); fg = free_indices('slot', G, own)
        used_g = G - len(fg)
        leftover = len(prev_offer & set(fp))           # letzter Takt angeboten, immer noch frei: kein Prio-Bedarf
        bp = bg = 0
        if b > 0:
            bg = min(b, max(0, min_gen - used_g))
            r = b - bg
            bp = r if leftover == 0 else min(1, r)
            bg += r - bp
        wp = window(fp, bp, P); wg = window(fg, bg, G)
        if os.path.exists(os.path.join(D, 'GOV_FREEZE')):      # vor Treiber-Neustarts: keine neuen Schritte
            wp = 0; wg = 0
        prev_offer = set(i for i in fp if i < wp)
        # alte Treiber lesen max(1, NSLOTS): Fenster 0 nur dicht, wenn slot_00 belegt ist -> notfalls selbst halten
        if wg == 0:
            if 'slot_00.lock' not in own:
                fh = open(os.path.join(D, 'slot_00.lock'), 'w')
                try:
                    fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB); own['slot_00.lock'] = fh
                except BlockingIOError:
                    fh.close()
        elif 'slot_00.lock' in own:
            own.pop('slot_00.lock').close()
        write('NPRIO', wp); write('NSLOTS', max(1, wg))
        st = (n, c, b, wp, wg)
        if st != last:
            log.write('%s schritte %d zert %d cap %d frei %d | prio frei %d bp %d -> NPRIO %d | allg frei %d bg %d -> NSLOTS %d%s\n' % (
                time.strftime('%H:%M:%S'), n, c, cap, b, len(fp), bp, wp, len(fg), bg, max(1, wg),
                ' (slot_00 gehalten)' if 'slot_00.lock' in own else '')); log.flush()
            last = st
        time.sleep(a.interval)


if __name__ == '__main__':
    main()
