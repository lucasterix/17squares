"""Hand-Änderungen an RESULT.md unter derselben Sperre wie tools/result_tables.py (F/schranke, 02.10.2026).
usage (in Python):  from result_edit import edit;  with edit() as doc: doc['s'] = doc['s'].replace(a, b)"""
import os, fcntl, contextlib
SDIR = os.environ['S']


@contextlib.contextmanager
def edit():
    p = os.path.join(SDIR, 'RESULT.md')
    with open(p + '.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        doc = dict(s=open(p).read())
        yield doc
        tmp = p + '.tmp'
        open(tmp, 'w').write(doc['s'])
        os.replace(tmp, p)
