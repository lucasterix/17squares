"""AUTO-Blöcke aus einer anderen RESULT.md-Fassung übernehmen (F/schranke, 02.10.2026).  Nur Standardbibliothek.

usage: python3 tools/merge_auto.py QUELLE.md
Seit 02.10. ≈ 17:00 rechnet tools/result_tables.py auf s18 (Mac-Interpreter fällt aus, siehe RESULT §9.5).  Die dort
erneuerten Blöcke <!-- AUTO-XYZ:BEGIN ... --> ... <!-- AUTO-XYZ:END --> ersetzen hier die gleichnamigen Blöcke in
RESULT.md, unter derselben Sperre wie alle Änderungen (RESULT.md.lock).  Alles außerhalb der Blöcke bleibt unberührt.
"""
import os, re, sys, fcntl
SDIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAT = re.compile(r'(<!-- AUTO-([A-Z0-9_]+):BEGIN.*?-->)(.*?)(<!-- AUTO-\2:END -->)', re.S)


def blocks(s):
    return {m.group(2): m.group(0) for m in PAT.finditer(s)}


def main():
    src = open(sys.argv[1]).read()
    new = blocks(src)
    p = os.path.join(SDIR, 'RESULT.md')
    with open(p + '.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        s = open(p).read()
        n = 0
        for name, blk in new.items():
            m = re.search(r'<!-- AUTO-%s:BEGIN.*?-->.*?<!-- AUTO-%s:END -->' % (name, name), s, re.S)
            if m and m.group(0) != blk:
                s = s[:m.start()] + blk + s[m.end():]; n += 1
        tmp = p + '.tmp'
        open(tmp, 'w').write(s)
        os.replace(tmp, p)
    print('AUTO-Blöcke übernommen: %d von %d' % (n, len(new)))


if __name__ == '__main__':
    main()
