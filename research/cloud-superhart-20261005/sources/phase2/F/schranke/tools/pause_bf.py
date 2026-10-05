"""Band-zuerst-Treiber anhalten, laufende Schritte zu Ende rechnen lassen (F/schranke, 03.10.2026): nur der Treiber
(argv[1] == B/tools/tree_driver.py, argv[2:4] == FAM RID) wird mit expliziter PID beendet; seine Schritte laufen als Waisen
weiter und legen ihre Zustände ab (Wiederanlauf übernimmt sie).  usage: python3 tools/pause_bf.py B FAM RID [FAM RID ...]"""
import os, sys, signal
B = sys.argv[1].rstrip('/'); pairs = list(zip(sys.argv[2::2], sys.argv[3::2]))
for pid in os.listdir('/proc'):
    if not pid.isdigit():
        continue
    try:
        a = open('/proc/%s/cmdline' % pid, 'rb').read().decode(errors='replace').split('\0')[:-1]
    except OSError:
        continue
    if len(a) > 3 and a[1] == B + '/tools/tree_driver.py' and (a[2], a[3]) in pairs:
        os.kill(int(pid), signal.SIGTERM); print('angehalten', a[2], a[3], pid)
