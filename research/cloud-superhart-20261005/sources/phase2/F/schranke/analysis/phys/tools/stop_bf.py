"""Band-zuerst-Bäume eines Verzeichnisses anhalten (F/schranke, 02.10.2026): Treiber (argv[1] == B/tools/tree_driver.py) und ihre
Schritte (Argumente unter B/state/) mit expliziten PIDs.  usage: python3 tools/stop_bf.py /root/schranke/bf [--do]"""
import os, sys, time, signal
B = sys.argv[1].rstrip('/'); do = '--do' in sys.argv
drv, stp = [], []
for pid in os.listdir('/proc'):
    if not pid.isdigit() or int(pid) == os.getpid():
        continue
    try:
        argv = open('/proc/%s/cmdline' % pid, 'rb').read().decode(errors='replace').split('\0')[:-1]
    except OSError:
        continue
    if len(argv) > 1 and argv[1] == B + '/tools/tree_driver.py':
        drv.append(int(pid))
    elif argv and argv[0] not in ('/usr/bin/time', 'nice') and any(a.startswith(B + '/state/') for a in argv):
        stp.append(int(pid))
print('Treiber %d, Schritte %d' % (len(drv), len(stp)))
if do:
    for p in drv:
        os.kill(p, signal.SIGTERM)
    time.sleep(2)
    for p in stp:
        try:
            os.kill(p, signal.SIGTERM)
        except OSError:
            pass
    print('beendet')
