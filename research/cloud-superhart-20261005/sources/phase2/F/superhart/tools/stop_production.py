"""Produktion anhalten (F/schranke, 02.10.2026, Auftrag: alle Kerne für den harten Kern): eigene Baumtreiber (argv[1] ==
'tools/tree_driver.py', Arbeitsverzeichnis S) und ihre laufenden Rechenschritte (Argumente mit S/state/) mit expliziten PIDs
beenden; Kommandozeilen nach S/stopped_<Zeit>.txt (Wiederanlauf).  Nicht berührt: S/bf (eigener Pfad), Proben in S/tmp,
Zertifikatsläufe (relative Pfade), Regler, Wächter.  usage: python3 tools/stop_production.py [--do]"""
import os, sys, time, signal
S = os.environ.get('S', '/root/schranke').rstrip('/')
do = '--do' in sys.argv
drivers, steps = [], []
for pid in os.listdir('/proc'):
    if not pid.isdigit() or int(pid) == os.getpid():
        continue
    try:
        argv = open('/proc/%s/cmdline' % pid, 'rb').read().decode(errors='replace').split('\0')[:-1]
        cwd = os.readlink('/proc/%s/cwd' % pid)
    except OSError:
        continue
    if len(argv) > 1 and argv[1] == 'tools/tree_driver.py' and cwd == S:
        drivers.append((int(pid), argv))
    elif any(a.startswith(S + '/state/') for a in argv) and any(os.path.basename(a) in ('node_init.py', 'rulecg.py', 'renorm.py', 'fresh_root.py',
                                                                                        'census_node.py', 'burns_leaf.py', 'carve_step.py') for a in argv) \
            and argv[0] not in ('/usr/bin/time', 'nice'):
        steps.append((int(pid), argv))
print('Treiber %d, Schritte %d' % (len(drivers), len(steps)))
if do:
    out = os.path.join(S, 'stopped_%s.txt' % time.strftime('%Y%m%d_%H%M%S'))
    with open(out, 'w') as fh:
        for pid, argv in drivers:
            fh.write('%d\t%s\n' % (pid, ' '.join(argv)))
    for pid, argv in drivers:
        os.kill(pid, signal.SIGTERM)
    time.sleep(2)
    for pid, argv in steps:
        try:
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass
    print('beendet; Kommandozeilen in', out)
else:
    for pid, argv in (drivers[:3] + steps[:5]):
        print(pid, ' '.join(argv)[:150])
