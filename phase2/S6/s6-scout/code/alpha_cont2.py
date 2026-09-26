"""FLOAT alpha-continuation (second round): the Burns-derived optimum of C(28.5 deg, 5) found by the extra search
(runs/t1_class_extra.jsonl, L = 4.693996: Burns block with ONE square clamped to alpha), continued down to 15 deg
and up to 32 deg, plus the best (27.5, 5) optimum of the same search.  Same machinery as alpha_cont.py.
Usage: alpha_cont2.py OUT.jsonl
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alpha_cont import run

D = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S6/s6-scout'


def best_of(spec):
    rows = [json.loads(l) for l in open(D + '/runs/t1_class_extra.jsonl')]
    rows = [r for r in rows if r.get('spec') == spec and r.get('L') and r.get('X') is not None]
    rows.sort(key=lambda r: r['L'])
    return rows[0] if rows else None


def main():
    out = sys.argv[1]
    f = open(out, 'a')
    t0 = time.process_time()
    r = best_of('28.5:5:240:mix')
    down = [28.5, 28.0, 27.5, 27.0, 26.5, 26.0, 25.5, 25.0, 24.5, 24.0, 23.5, 23.0, 22.5, 22.0, 21.5, 21.0, 20.5, 20.0,
            19.0, 18.0, 17.0, 16.0, 15.0]
    up = [29.0, 29.5, 30.0, 31.0, 32.0]
    run('Burns-clamp1', r, down, f)
    run('Burns-clamp1', r, up, f)
    r2 = best_of('27.5:5:240:mix')
    if r2 is not None and r2['L'] < 4.7071:
        run('extra-27.5', r2, [27.5, 27.0, 26.0, 25.0, 24.0, 23.0, 22.0, 21.0, 20.0], f)
    f.write(json.dumps(dict(kind='done', cpu_s=round(time.process_time() - t0, 1))) + '\n')
    f.close()


if __name__ == '__main__':
    main()
