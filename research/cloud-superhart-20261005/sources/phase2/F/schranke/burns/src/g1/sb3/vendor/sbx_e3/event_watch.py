"""Exit with a short report as soon as an important event appears in the logs (economical mode):
family/tree completion, local imports, errors, exact FAILs.  Polls every 60 s from the current end."""
import os, re, sys, time, glob
PAT = re.compile(r'(END tbnb_|^STOP|IMPORT|Traceback|MemoryError|Killed|\bFAIL\b|STATUS PASS| d=[0-9]+ error )')
IGN = re.compile(r'status.: .FAIL|JSPOOL .* MATCH')     # JS pool helper status and plain matches are not events
def files():
    return sorted(set(glob.glob('log_tbnb_*.txt') + glob.glob('log_cert_*.txt') + glob.glob('log_import_local.txt')
                      + glob.glob('log_import_tbnb_*.txt') + ['log_bnb2_e1p.txt', 'log_jspool_daemon.txt', 'log_jstied_daemon.txt']))
pos = {f: os.path.getsize(f) for f in files() if os.path.exists(f)}
while True:
    time.sleep(60)
    hits = []
    for f in files():
        if not os.path.exists(f):
            continue
        size = os.path.getsize(f); start = pos.get(f, 0)
        if size < start:
            start = 0
        if size > start:
            with open(f, errors='replace') as fh:
                fh.seek(start)
                for line in fh.read().splitlines():
                    if PAT.search(line) and not IGN.search(line):
                        hits.append('%s: %s' % (f, line[:220]))
        pos[f] = size
    if hits:
        print('\n'.join(hits[:12]))
        sys.exit(0)
