"""retro control (a): n-generic build regression, version control_a_replay_v1.

Replays 20 committed cons-free B1 records (runner snapshot b6989409..., mode cont, moveset v1, L0 4.90, no SLP)
with retro_search_v1.js --n 17 and compares every cons-free field bit-identically (JSON value equality of the
parsed records; floats are compared as the exact doubles written by JSON.stringify). The wall-clock field 'ms'
and the fields appended by retro (n, cpu_ms, retained) are excluded. Extra: 3 CMP1 records of cons-obst (pinned
runner bd7db178 with --slpBelow 4.70; raw log excluded from Git, sha256 in cons-obst EXCLUDED_FILES_MANIFEST.json)
are replayed with the in-run SLP path, to cover slp_polish_n_v1.js at n = 17.
Usage (from retro/): python controls/control_a_replay_v1.py      -> controls/control_a_result_v1.json
At most 3 node processes run at a time.
"""
import hashlib, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
B1 = os.path.join(REPO, 'teams', 'team-b', 'runs', '20260923-01', 'cons-free', 'campaigns', 'B1')
CMP1 = os.path.join(REPO, 'teams', 'team-b', 'runs', '20260924-04', 'cons-obst', 'campaigns', 'CMP1')
OUT = os.path.join(HERE, 'controls', 'control_a_runs')
SEL_B1 = {('uniform', 1101): [0, 1, 2, 3, 4, 5, 55], ('grid', 1102): [0, 1, 2, 3, 4, 55], ('insert', 1103): [0, 1, 2, 3, 4, 5, 46]}
SEL_CMP1 = {('uniform', 4601): [0], ('grid', 4602): [0], ('insert', 4603): [81]}
EXCL = {'ms', 'n', 'cpu_ms', 'retained'}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def load(path):
    d = {}
    for line in open(path, encoding='utf-8'):
        r = json.loads(line)
        d[r['start']] = r
    return d


def jobs():
    out = []
    for (tag, base, sel, extra) in (('B1', B1, SEL_B1, []), ('CMP1', CMP1, SEL_CMP1, ['--slpBelow', '4.70'])):
        for (fam, seed), ks in sel.items():
            for k in ks:
                od = os.path.join(OUT, f'{tag}_{fam}_{k}')
                cmd = ['node', os.path.join(HERE, 'retro_search_v1.js'), '--n', '17', '--seed', str(seed), '--family', fam,
                       '--first', str(k), '--starts', '1', '--L0', '4.90', '--out', od, '--quiet'] + extra
                out.append((tag, base, fam, seed, k, od, cmd))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    J = jobs()
    running, results = [], []
    t0 = time.time()
    queue = list(J)
    while queue or running:
        while queue and len(running) < 3:
            j = queue.pop(0)
            if os.path.exists(os.path.join(j[5], 'starts.jsonl')):
                os.remove(os.path.join(j[5], 'starts.jsonl'))
            running.append((j, subprocess.Popen(j[6], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)))
        time.sleep(0.2)
        for item in list(running):
            j, p = item
            if p.poll() is not None:
                so, se = p.communicate()
                running.remove(item)
                results.append((j, p.returncode, so, se))
    rows, ok_all, cpu_ms = [], True, 0.0
    for (tag, base, fam, seed, k, od, cmd), rc, so, se in sorted(results, key=lambda x: (x[0][0], x[0][2], x[0][4])):
        ref = load(os.path.join(base, fam, 'starts.jsonl'))[k]
        new = load(os.path.join(od, 'starts.jsonl'))[k]
        cpu_ms += new.get('cpu_ms', 0)
        diffs = []
        for key in sorted(set(ref) | set(new)):
            if key in EXCL:
                continue
            if key not in ref or key not in new:
                diffs.append(f'missing:{key}')
            elif ref[key] != new[key]:
                diffs.append(key)
        same_order = [k2 for k2 in ref if k2 not in EXCL] == [k2 for k2 in new if k2 not in EXCL]
        ok = rc == 0 and not diffs and same_order
        ok_all = ok_all and ok
        rows.append({'set': tag, 'family': fam, 'seed': seed, 'start': k, 'exit': rc, 'bit_identical': ok, 'field_order_identical': same_order,
                     'diff_fields': diffs, 'L_repaired': new.get('L_repaired'), 'L_slp': new.get('L_slp'), 'evals': new.get('evals'),
                     'ref_ms': ref.get('ms'), 'new_cpu_ms': new.get('cpu_ms'), 'stderr': se[-300:]})
    res = {'control': 'a (n-generic build regression)', 'tool': 'controls/control_a_replay_v1.py',
           'runner': 'retro_search_v1.js', 'runner_sha256': sha(os.path.join(HERE, 'retro_search_v1.js')),
           'kernel_sha256': sha(os.path.join(HERE, 'lib', 'core_v1.js')), 'slp_sha256': sha(os.path.join(HERE, 'slp_polish_n_v1.js')),
           'retain_sha256': sha(os.path.join(HERE, 'retain_n_v1.js')),
           'reference_logs': {f'B1/{f}/starts.jsonl': sha(os.path.join(B1, f, 'starts.jsonl')) for f in ('uniform', 'grid', 'insert')} |
                             {f'CMP1/{f}/starts.jsonl': sha(os.path.join(CMP1, f, 'starts.jsonl')) for f in ('uniform', 'grid', 'insert')},
           'excluded_fields': sorted(EXCL), 'n_B1_replayed': sum(1 for r in rows if r['set'] == 'B1'),
           'n_B1_bit_identical': sum(1 for r in rows if r['set'] == 'B1' and r['bit_identical']),
           'n_CMP1_replayed': sum(1 for r in rows if r['set'] == 'CMP1'),
           'n_CMP1_bit_identical': sum(1 for r in rows if r['set'] == 'CMP1' and r['bit_identical']),
           'PASS': ok_all, 'cpu_seconds_node': cpu_ms / 1000, 'wall_seconds': time.time() - t0, 'rows': rows}
    with open(os.path.join(HERE, 'controls', 'control_a_result_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: res[k] for k in ('PASS', 'n_B1_replayed', 'n_B1_bit_identical', 'n_CMP1_replayed', 'n_CMP1_bit_identical', 'cpu_seconds_node', 'wall_seconds')}))
    return 0 if ok_all else 1


if __name__ == '__main__':
    sys.exit(main())
