"""Melder auf dem Mac (F/schranke, 02.10.2026): wartet, bis es etwas zu tun gibt, und endet dann mit einer Meldung.

usage: python3 tools/watch_notify.py [--max_min 120] [--every 300]
Endet, sobald
  - ein Wächter (state/root_watch_problems.json auf s17/s18) ein neues, hier noch nicht gesehenes Problem meldet
    (gesehen: tmp/root_watch_seen.json; neue Schlüssel werden beim Melden eingetragen),
  - ein Umzug fertig ist (logs/migrate_*.log mit 'nach s18 verschoben', noch nicht gemeldet),
  - der Kettenbeobachter einen Alarm schreibt (burns/ALARM_*.json),
  - oder nach --max_min Minuten (Routineprüfung).
"""
import os, sys, json, time, glob, subprocess, argparse
K = os.path.expanduser('~/.ssh/s17_hetzner_ed25519')
HOSTS = {'s17': ['ssh', '-n', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=20', 's17'],
         's18': ['ssh', '-n', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=20', '-i', K, '-o', 'IdentitiesOnly=yes', 'root@204.168.253.23']}


def fetch(h):
    try:
        r = subprocess.run(HOSTS[h] + ['cat /root/schranke/state/root_watch_problems.json'], capture_output=True, text=True, timeout=60)
        return json.loads(r.stdout)
    except Exception as e:
        return dict(error=repr(e)[:200])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--max_min', type=float, default=120); ap.add_argument('--every', type=float, default=300)
    a = ap.parse_args()
    sp = 'tmp/root_watch_seen.json'
    seen = set(json.load(open(sp))) if os.path.exists(sp) else set()
    t0 = time.time()
    while True:
        msgs = []; newkeys = []
        for h in HOSTS:
            d = fetch(h)
            if 'error' in d:
                continue
            for p in d.get('problems', []):
                k = h + ':' + p['key']
                if k not in seen:
                    newkeys.append(k); msgs.append('%s %-12s %s %s %s' % (h, p['kind'], p.get('tree', ''), p.get('node', ''), p['msg']))
            for x in d.get('actions', []):
                k = h + ':action:' + d.get('t', '') + ':' + x
                if k not in seen:
                    newkeys.append(k); msgs.append('%s AKTION %s (%s)' % (h, x, d.get('t')))
        for p in glob.glob('logs/migrate_*.log'):
            txt = open(p).read()
            k = 'migrate:' + os.path.basename(p) + ':' + str(len(txt))
            if 'nach s18 verschoben' in txt and k not in seen:
                newkeys.append(k); msgs.append('Umzug fertig: ' + txt.strip().splitlines()[-1])
        for p in glob.glob('burns/ALARM_*.json'):
            k = 'alarm:' + os.path.basename(p)
            if k not in seen:
                newkeys.append(k); msgs.append('KETTENALARM ' + p)
        if msgs:
            seen |= set(newkeys); json.dump(sorted(seen), open(sp, 'w'))
            print('%s MELDUNG' % time.strftime('%H:%M:%S')); print('\n'.join(msgs)); return
        if time.time() - t0 > a.max_min * 60:
            print('%s Routineprüfung nach %.0f min, nichts Neues' % (time.strftime('%H:%M:%S'), a.max_min)); return
        time.sleep(a.every)


if __name__ == '__main__':
    main()
