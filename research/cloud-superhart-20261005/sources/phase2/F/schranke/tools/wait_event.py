"""Ereignis-Wächter für die Durchsicht durch den Agenten (F/schranke, 04.10.2026, 22:00; ersetzt tools/wait_event.sh).

Nur lesend.  Prüft alle INTERVAL Sekunden (Standard 120) die Bäume aus tmp/watch_trees.txt (Zeilen: HOST FTDIR FAM RID,
HOST = mac | s17), die Wurzelkette und die automatischen Prüfungen.  Endet mit einer Meldung, sobald etwas eine Durchsicht
braucht (wie früher tools/root_watch.py auf den Servern):
  - Wurzelschluss oder Baumübernahme (tmp/rr_lib/autocert.log), Ende einer Kettenrunde (tmp/rr_lib/summary.txt);
  - neue FEHLER-Zeilen in einem Baum-Log; Zahl der laufenden Baumtreiber je Rechner geändert;
  - Rechenschritt (rulecg/node_init/renorm) länger als LONG_H Stunden (Standard 4), nur neu überschrittene;
  - Baum-Log seit STALL_H Stunden (Standard 3) ohne neue Zeile, obwohl der Treiber läuft;
  - spätestens nach MAXWAIT Sekunden (Standard 2700): Lagebericht für die regelmäßige Durchsicht.
usage: python3 tools/wait_event.py
"""
import os, re, sys, time, subprocess, json
M = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke'
INTERVAL = float(os.environ.get('INTERVAL', '120')); MAXWAIT = float(os.environ.get('MAXWAIT', '2700'))
LONG = float(os.environ.get('LONG_H', '4')) * 3600; STALL = float(os.environ.get('STALL_H', '3')) * 3600
SSH = ['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=20', 's17']


def trees():
    out = []
    for line in open(os.path.join(M, 'tmp', 'watch_trees.txt')):
        f = line.split()
        if len(f) == 4 and not line.startswith('#'):
            out.append(tuple(f))
    return out


def etime_s(s):
    d = 0
    if '-' in s:
        d, s = s.split('-'); d = int(d)
    p = [int(x) for x in s.split(':')]
    while len(p) < 3:
        p.insert(0, 0)
    return d * 86400 + p[0] * 3600 + p[1] * 60 + p[2]


def snapshot():
    snap = {}
    log = os.path.join(M, 'tmp', 'rr_lib', 'autocert.log')
    try:
        snap['close'] = [l.strip() for l in open(log) if re.search('Wurzelschluss eingetragen|übernommen', l)]
    except OSError:
        snap['close'] = []
    snap['rounds'] = open(os.path.join(M, 'tmp', 'rr_lib', 'summary.txt')).read().splitlines()
    # Prozesse: Mac lokal, s17 per ssh (etime in Sekunden)
    procs = {}
    r = subprocess.run(['ps', '-Ao', 'pid=,etime=,args='], capture_output=True, text=True).stdout
    procs['mac'] = [(int(l.split(None, 2)[0]), etime_s(l.split(None, 2)[1]), l.split(None, 2)[2]) for l in r.splitlines() if l.strip()]
    try:
        r = subprocess.run(SSH + ['ps -eo pid=,etimes=,args='], capture_output=True, text=True, timeout=60).stdout
        procs['s17'] = [(int(l.split(None, 2)[0]), int(l.split(None, 2)[1]), l.split(None, 2)[2]) for l in r.splitlines() if l.strip()]
    except Exception:
        procs['s17'] = None
    snap['drivers'] = {h: (None if p is None else sum(1 for _, _, a in p if 'tree_driver.py' in a and '/ft_' in a)) for h, p in procs.items()}
    snap['long'] = {}
    for h, p in procs.items():
        for pid, et, a in (p or []):
            if re.search(r'tools/(rulecg|node_init|renorm)\.py', a) and not a.startswith('/usr/bin/time') and et > LONG:
                snap['long']['%s:%d' % (h, pid)] = '%s %.1f h: %s' % (h, et / 3600, ' '.join(a.split()[1:4])[-150:])
    # Baum-Logs: FEHLER-Zahl und Alter der letzten Zeile
    snap['err'] = {}; snap['age'] = {}
    now = time.time()
    for host, ft, fam, rid in trees():
        lg = os.path.join(M, ft, 'logs', 'tree_%s_%s.log' % (fam, rid))
        if host == 'mac':
            try:
                snap['err'][ft] = sum(1 for l in open(lg) if 'FEHLER' in l); snap['age'][ft] = now - os.path.getmtime(lg)
            except OSError:
                pass
        else:
            try:
                r = subprocess.run(SSH + ['grep -c FEHLER %s; echo $(( $(date +%%s) - $(stat -c %%Y %s) ))' % (lg, lg)],
                                   capture_output=True, text=True, timeout=60).stdout.split()
                snap['err'][ft] = int(r[0]); snap['age'][ft] = float(r[1])
            except Exception:
                pass
    return snap


def main():
    s0 = snapshot(); t0 = time.time()
    stale0 = {ft for ft, a in s0['age'].items() if a > STALL}
    while True:
        time.sleep(INTERVAL)
        s = snapshot(); ev = []
        if len(s['close']) > len(s0['close']):
            ev.append('Schluss/Übernahme: ' + ' | '.join(s['close'][len(s0['close']):]))
        if len(s['rounds']) > len(s0['rounds']):
            ev.append('Kettenrunde beendet: ' + ' | '.join(s['rounds'][len(s0['rounds']):]))
        for ft, n in s['err'].items():
            if n > s0['err'].get(ft, n):
                ev.append('FEHLER in %s: %d neue Zeilen' % (ft, n - s0['err'][ft]))
        for h, n in s['drivers'].items():
            if n is not None and s0['drivers'].get(h) is not None and n != s0['drivers'][h]:
                ev.append('Baumtreiber %s: %d -> %d' % (h, s0['drivers'][h], n))
        for k, v in s['long'].items():
            if k not in s0['long']:
                ev.append('langer Schritt (> %.0f h): %s' % (LONG / 3600, v))
        for ft, a in s['age'].items():
            if a > STALL and ft not in stale0:
                ev.append('Stillstand: %s seit %.1f h ohne neue Zeile im Baum-Log' % (ft, a / 3600))
        if ev:
            print('EREIGNIS ' + time.strftime('%H:%M'))
            print('\n'.join(ev))
            return
        if time.time() - t0 >= MAXWAIT:
            print('LAGEBERICHT %s nach %d min ohne Ereignis; Treiber %s; lange Schritte: %s' % (
                time.strftime('%H:%M'), (time.time() - t0) / 60, json.dumps(s['drivers']), '; '.join(s['long'].values()) or 'keine'))
            return


if __name__ == '__main__':
    main()
