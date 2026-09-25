"""Non-author pin check for SN-REDOCK prereg.json (snredock-codecheck).

Replay: python check_pins_v1.py   (from this directory; read-only git show only)
Checks every pin (file bytes and, when a commit is given, the committed blob),
lists files in snredock/ that carry no pin, and checks every governing document.
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.join(os.path.dirname(HERE), 'snredock')
ROOT = subprocess.check_output(['git', '-C', HERE, 'rev-parse', '--show-toplevel'], text=True).strip()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    p = json.load(open(os.path.join(SN, 'prereg.json'), encoding='utf-8'))
    bad = 0
    out = []
    for pin in p['pins']:
        fb = open(os.path.join(SN, pin['path']), 'rb').read()
        ok_file = sha(fb) == pin['sha256']
        blob = '-'
        if pin.get('commit') and pin.get('source_path'):
            try:
                b = subprocess.check_output(['git', '-C', ROOT, 'show', pin['commit'] + ':' + pin['source_path']])
                blob = 'OK' if sha(b) == pin['sha256'] else 'MISMATCH'
            except subprocess.CalledProcessError:
                blob = 'ERR'
        if not ok_file or blob in ('MISMATCH', 'ERR'):
            bad += 1
        extra = {k: v for k, v in pin.items() if k not in ('path', 'sha256', 'commit', 'source_path')}
        out.append((ok_file, pin['path'], (pin.get('commit') or '-')[:12], blob, json.dumps(extra)[:120]))
    for o in out:
        print(*o)
    pinned = {x['path'] for x in p['pins']}
    for dp, dn, fn in os.walk(SN):
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), SN).replace(os.sep, '/')
            if rel not in pinned:
                print('UNPINNED', rel)
    for d in p['documents']:
        b = subprocess.check_output(['git', '-C', ROOT, 'show', d['commit'] + ':' + d['path']])
        ok = sha(b) == d['sha256']
        if not ok:
            bad += 1
        print('doc', ok, d['commit'][:8], d['path'], '|', d['role'][:60])
    print('pins', len(p['pins']), 'documents', len(p['documents']), 'bad', bad)
    if bad:
        sys.exit(1)


if __name__ == '__main__':
    main()
