"""Band-zuerst-Bäume eines Verzeichnisses anhalten (F/schranke, 02./03.10.2026): Treiber (argv[1] == B/tools/tree_driver.py) und
ihre Schritte (Argumente unter B/state/) mit expliziten PIDs; optional nur bestimmte Bäume (FAM RID ...).
usage: python3 tools/stop_bf.py /root/schranke/bf2 [--do] [FAM RID [FAM RID ...]]"""
import os, sys, time, signal
args = [x for x in sys.argv[1:] if x != '--do']; do = '--do' in sys.argv
B = args[0].rstrip('/'); pairs = list(zip(args[1::2], args[2::2]))


def mine(argv):
    if not pairs:
        return True
    for fam, rid in pairs:
        if len(argv) > 3 and argv[2] == fam and argv[3] == rid:
            return True
        for a in argv:
            b = os.path.basename(a)
            if b.startswith('%s_%s.' % (fam, rid)) or b.startswith('%s_%s_' % (fam, rid)) or b.startswith('cls_%s_%s.' % (fam, rid)):
                return True
    return False


drv, stp = [], []
for pid in os.listdir('/proc'):
    if not pid.isdigit() or int(pid) == os.getpid():
        continue
    try:
        argv = open('/proc/%s/cmdline' % pid, 'rb').read().decode(errors='replace').split('\0')[:-1]
    except OSError:
        continue
    if len(argv) > 1 and argv[1] == B + '/tools/tree_driver.py' and mine(argv):
        drv.append(int(pid))
    elif argv and argv[0] not in ('/usr/bin/time', 'nice') and any(a.startswith(B + '/state/') for a in argv) and mine(argv):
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
