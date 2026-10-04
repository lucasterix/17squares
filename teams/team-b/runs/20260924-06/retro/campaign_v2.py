"""retro campaign driver, version campaign_v2 = campaign_v1 plus the preregistered n29 condition (prereg.json, instances.n29.condition):
n29 runs only if cpu_ledger.json total_before_n29_cpu_s <= 7200 (campaign_v1 required run=true and could not execute the
conditional instance). No parameter, seed, guard or procedure differs from campaign_v1.

usage (from retro/): python campaign_v1.py n28     (or n29, only if prereg's condition for n29 holds)
Reads prereg.json (never modifies it), writes runs/<inst>/pins.json at launch, then runs the three families in
parallel (3 node processes at most), one runner call per start (retro_search_v1.js --first k --starts 1), starts
k = 0..K-1 in order. Before launching each start it checks the preregistered CPU guard: session CPU before the
campaign (prereg field) + CPU of all completed starts of this campaign must be below guard_session_cpu_s; otherwise
no further start is launched (recorded as 'hard stop'). A runner call exceeding the per-call safety timeout is
killed and recorded (never retried). Output: runs/<inst>/<family>/starts.jsonl (+ retained/ FROZEN|NEAR files from
the runner) and runs/<inst>/campaign_record.json. Resumable: starts already present in starts.jsonl are skipped.
"""
import hashlib, json, os, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
LOCK = threading.Lock()


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def done_starts(path):
    s, cpu = set(), 0.0
    if os.path.exists(path):
        for line in open(path, encoding='utf-8'):
            r = json.loads(line)
            s.add(r['start'])
            cpu += r['cpu_ms'] / 1000
    return s, cpu


def main():
    inst = sys.argv[1]
    pre = json.load(open(os.path.join(HERE, 'prereg.json'), encoding='utf-8'))
    I = pre['instances'][inst]
    cond_ok = inst == 'n29' and json.load(open(os.path.join(HERE, 'cpu_ledger.json')))['total_before_n29_cpu_s'] <= 7200
    if not (I.get('run', False) or cond_ok):
        raise SystemExit(f'instance {inst} is not scheduled to run in prereg.json')
    base = os.path.join(HERE, 'runs', inst)
    os.makedirs(base, exist_ok=True)
    pins = {'prereg_sha256': sha(os.path.join(HERE, 'prereg.json')), 'launched_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
            'files_sha256': {f: sha(os.path.join(HERE, f)) for f in pre['pinned_files']}, 'node': subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip(),
            'instance': I}
    pf = os.path.join(base, 'pins.json')
    if not os.path.exists(pf):
        with open(pf, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(pins, f, indent=1)
    for k, v in pins['files_sha256'].items():
        if v != pre['pinned_sha256'][k]:
            raise SystemExit(f'pinned file changed since prereg: {k}')
    P = I['params']
    guard = I['guard_session_cpu_s']
    before = I['session_cpu_before_s'] if inst == 'n28' else json.load(open(os.path.join(HERE, 'cpu_ledger.json')))['total_before_n29_cpu_s']
    fams = I['families']
    state = {'cpu': 0.0, 'stopped': False, 'killed': []}
    for fam in fams:
        _, c = done_starts(os.path.join(base, fam['family'], 'starts.jsonl'))
        state['cpu'] += c

    def loop(fam):
        od = os.path.join(base, fam['family'])
        os.makedirs(od, exist_ok=True)
        have, _ = done_starts(os.path.join(od, 'starts.jsonl'))
        for k in range(I['starts_per_family']):
            if k in have:
                continue
            with LOCK:
                if before + state['cpu'] >= guard:
                    state['stopped'] = True
                    return
            cmd = ['node', os.path.join(HERE, 'retro_search_v1.js'), '--n', str(I['n']), '--seed', str(fam['seed']), '--family', fam['family'],
                   '--first', str(k), '--starts', '1', '--L0', repr(P['L0']), '--polishBelow', repr(P['polishBelow']), '--slpBelow', repr(P['slpBelow']),
                   '--retainThr', repr(P['retainThr']), '--maxMin', str(P['maxMin']), '--maxEvals', repr(P['maxEvals']), '--out', od, '--quiet']
            try:
                subprocess.run(cmd, capture_output=True, text=True, timeout=I['per_call_safety_timeout_s'])
            except subprocess.TimeoutExpired:
                with LOCK:
                    state['killed'].append([fam['family'], k])
                    state['cpu'] += I['per_call_safety_timeout_s']
                continue
            last = None
            for line in open(os.path.join(od, 'starts.jsonl'), encoding='utf-8'):
                last = json.loads(line)
            with LOCK:
                state['cpu'] += last['cpu_ms'] / 1000

    t0 = time.time()
    th = [threading.Thread(target=loop, args=(f,)) for f in fams]
    for t in th:
        t.start()
    for t in th:
        t.join()
    rec = {'tool': 'campaign_v2.py', 'n29_condition_used': cond_ok, 'instance': inst, 'finished_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'wall_seconds_this_call': time.time() - t0,
           'campaign_cpu_s': state['cpu'], 'session_cpu_before_s': before, 'guard_session_cpu_s': guard, 'hard_stop_triggered': state['stopped'],
           'killed_calls': state['killed'], 'starts_done': {f['family']: len(done_starts(os.path.join(base, f['family'], 'starts.jsonl'))[0]) for f in fams}}
    with open(os.path.join(base, 'campaign_record.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(rec))


if __name__ == '__main__':
    main()
