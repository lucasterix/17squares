"""cons-infl: MANIFEST.json (sha256 + size of every file in this directory) and compact generation summaries for the
large, deterministic, regenerable stage-1 logs (proposed EXCLUDED from Git; the spawner decides).
For every starts.jsonl larger than 1 MB, writes <dir>/starts_summary.jsonl: one line per start with the fields
start, seed, family, rng_state_at_start, rng_state_at_end, L_billiard, L_final_raw, L_repaired (17 significant
digits), billiard_calls, counters, ms -- enough to identify and replay any start (node <runner> --seed S --family F
--first k --starts 1 --protocol P, see the campaign record) and to verify the replay (RNG end state, sides).
Usage: python tools/manifest_v1.py
"""
import hashlib, json, os

D = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
BIG = 1_000_000


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    summaries = []
    for root, _, files in os.walk(D):
        for fn in files:
            p = os.path.join(root, fn)
            if fn == 'starts.jsonl' and os.path.getsize(p) > BIG:
                out = os.path.join(root, 'starts_summary.jsonl')
                with open(p, encoding='utf-8') as f, open(out, 'w', encoding='utf-8', newline='\n') as g:
                    for l in f:
                        if not l.strip():
                            continue
                        r = json.loads(l)
                        s = {k: r.get(k) for k in ('start', 'seed', 'family', 'n', 'rng_state_at_start', 'rng_state_at_end', 'billiard_calls', 'counters', 'ms')}
                        for k in ('L_billiard', 'L_final_raw', 'L_repaired'):
                            s[k] = repr(r.get(k))
                        s['retained'] = r.get('retained')
                        g.write(json.dumps(s, separators=(',', ':')) + '\n')
                summaries.append((os.path.relpath(p, D).replace(os.sep, '/'), os.path.relpath(out, D).replace(os.sep, '/')))
    excl = {a for a, _ in summaries}
    entries = []
    for root, _, files in os.walk(D):
        for fn in sorted(files):
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, D).replace(os.sep, '/')
            if rel == 'MANIFEST.json':
                continue
            e = {'path': rel, 'bytes': os.path.getsize(p), 'sha256': sha(p)}
            if rel in excl:
                e['proposed'] = 'EXCLUDE_FROM_GIT (deterministic, regenerable; compact summary in the sibling starts_summary.jsonl)'
            elif rel.startswith('scratch') or '/__pycache__/' in rel or rel.startswith('tools/__pycache__'):
                e['proposed'] = 'EXCLUDE_FROM_GIT (scratch / cache, not a deliverable)'
            entries.append(e)
    entries.sort(key=lambda e: e['path'])
    rec = {'tool': 'tools/manifest_v1.py', 'note': 'sha256 of the working-copy bytes (LF, written with newline=\\n)', 'n_files': len(entries),
           'total_bytes': sum(e['bytes'] for e in entries), 'excluded_bytes': sum(e['bytes'] for e in entries if 'proposed' in e),
           'summaries': [{'full_log': a, 'summary': b} for a, b in summaries], 'files': entries}
    with open(os.path.join(D, 'MANIFEST.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1); f.write('\n')
    print(json.dumps({'n_files': rec['n_files'], 'total_MB': rec['total_bytes'] / 1e6, 'excluded_MB': rec['excluded_bytes'] / 1e6, 'summaries': len(summaries)}))


if __name__ == '__main__':
    main()
