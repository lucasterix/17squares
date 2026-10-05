"""Plätze nach einem Treiber-Neustart schrittweise freigeben (F/schranke, 01.10.2026).

usage: source env.sh; python3 tools/slot_ramp.py TARGET
Nach dem Beenden alter Treiber rechnen deren Schritte als verwaiste Prozesse weiter, belegen aber keinen Platz mehr.
Damit der Rechner nicht überbucht wird, setzt dieses Skript jede Minute slots/NSLOTS = max(1, TARGET - Zahl der
verwaisten Schritte) und endet, sobald keiner mehr läuft (NSLOTS = TARGET).  Verwaist = '/usr/bin/time ... tools/...'
dessen Elternprozess weder ein Baumtreiber noch eine Shell/xargs-Warteschlange ist.
"""
import os, sys, time, subprocess
SDIR = os.environ['S']


def orphans():
    ps = ['ps', '-Ao', 'pid=,ppid=,args='] if sys.platform == 'darwin' else ['ps', '-eo', 'pid=,ppid=,args=']
    rows = []
    for line in subprocess.run(ps, capture_output=True, text=True).stdout.splitlines():
        parts = line.split(None, 2)
        if len(parts) == 3:
            rows.append((int(parts[0]), int(parts[1]), parts[2]))
    args = {pid: a for pid, ppid, a in rows}
    n = 0
    for pid, ppid, a in rows:
        if a.startswith('/usr/bin/time') and 'tools/' in a:
            pa = args.get(ppid, '')
            if 'tree_driver.py' not in pa and 'bash' not in pa and 'xargs' not in pa:
                n += 1
    return n


def main():
    target = int(sys.argv[1])
    f = os.path.join(SDIR, 'slots', 'NSLOTS')
    while True:
        n = orphans()
        open(f, 'w').write('%d\n' % max(1, target - n))
        print('%s verwaist %d -> NSLOTS %d' % (time.strftime('%H:%M:%S'), n, max(1, target - n)), flush=True)
        if n == 0:
            break
        time.sleep(60)


if __name__ == '__main__':
    main()
