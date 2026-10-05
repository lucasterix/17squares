"""Server-Abschaltung vorbereiten (F/schranke, 03.10.2026): alle eigenen Prozesse dieses Rechners auflisten und (mit --do)
mit expliziten PIDs beenden.  Eigen = Arbeitsverzeichnis /root/schranke oder darunter UND Kommandozeile mit unseren
Werkzeugen (tools/, code/verify_box.js, Schleifen-Skripte).  Reihenfolge: Schleifen und Regler (nichts startet neu),
dann Baumtreiber, dann Rechenschritte und Prüfungen.  Fremde Prozesse (andere Session) werden nicht berührt.
usage: python3 tools/shutdown_mine.py [--do]"""
import os, sys, time, signal
ROOT = '/root/schranke'; do = '--do' in sys.argv; me = os.getpid(); pp = os.getppid()
LOOPS = ('auto_cert2.sh', 'bf_cert_loop.sh', 'root_watch_loop.sh', 'budget_guard.sh', 'slot_gov.py', 'wtransfer_agent.py', 'run.sh',
         'cover_probe.py', 'core_probe.py', 'profile_variants.py', 'probe_rounds.py', 'split_probe.py', 'profile_batch.py')
groups = {0: [], 1: [], 2: []}
for pid in os.listdir('/proc'):
    if not pid.isdigit() or int(pid) in (me, pp):
        continue
    try:
        argv = open('/proc/%s/cmdline' % pid, 'rb').read().decode(errors='replace').split('\0')[:-1]
        cwd = os.readlink('/proc/%s/cwd' % pid)
    except OSError:
        continue
    if not argv or not (cwd == ROOT or cwd.startswith(ROOT + '/')):
        continue
    line = ' '.join(argv)
    if not any(k in line for k in ('tools/', 'code/verify_box.js', 'tmp/root_rr', 'tmp/rr/', 'tmp/sb', 'tmp/cp', 'tmp/pv')):
        continue
    if 'shutdown_mine.py' in line:
        continue
    base = [os.path.basename(a) for a in argv]
    if any(b in LOOPS for b in base):
        g = 0
    elif 'tree_driver.py' in base:
        g = 1
    else:
        g = 2
    groups[g].append((int(pid), cwd, line[:150]))
for g, name in ((0, 'Schleifen/Regler/Proben'), (1, 'Baumtreiber'), (2, 'Schritte/Prüfungen')):
    print('%s: %d' % (name, len(groups[g])))
    for pid, cwd, line in groups[g][:6]:
        print('   %d %s | %s' % (pid, cwd.replace(ROOT, '~'), line))
if do:
    for g in (0, 1, 2):
        for pid, _, _ in groups[g]:
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                pass
        time.sleep(3)
    print('beendet')
