"""retro smoke at n = 28, version smoke_n28_v1 (<= 10 CPU-min total; throughput measurement only, before prereg).

Three families in parallel (3 node processes), smoke seeds 92801/92802/92803 (NOT the prereg seeds). Each family
runs starts 0, 1, 2, ... one per node call with the n-generic parameters proposed for the campaign (L0, polishBelow,
slpBelow by the n-scaling rule in prereg.json) and the cons-free default caps (maxMin 1500, no evaluation cap).
Per-family hard budget 195 s: each call gets timeout = remaining budget; a killed start is recorded as such.
Output: smoke/n28/<family>/starts.jsonl (from the runner) and smoke/smoke_n28_result_v1.json.
Usage (from retro/): python smoke/smoke_n28_v1.py
"""
import json, os, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = 28
SCALE = (N / 17) ** 0.5
L0 = 4.90 * SCALE
POLISH = 4.76 * SCALE
T_PREV = 3 + 2 * 2 ** 0.5
SLP = T_PREV + (4.70 - 4.675530093604551) * SCALE
FAMS = [('uniform', 92801), ('grid', 92802), ('insert', 92803)]
BUDGET = 195.0
out = {}


def fam_loop(fam, seed):
    od = os.path.join(HERE, 'smoke', 'n28', fam)
    os.makedirs(od, exist_ok=True)
    used, k, log = 0.0, 0, []
    while BUDGET - used > 10:
        cmd = ['node', os.path.join(HERE, 'retro_search_v1.js'), '--n', str(N), '--seed', str(seed), '--family', fam, '--first', str(k), '--starts', '1',
               '--L0', repr(L0), '--polishBelow', repr(POLISH), '--slpBelow', repr(SLP), '--retainThr', repr(T_PREV), '--out', od, '--quiet']
        t0 = time.time()
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=BUDGET - used)
            dt = time.time() - t0
            log.append({'start': k, 'exit': p.returncode, 'wall': dt, 'killed': False})
        except subprocess.TimeoutExpired:
            dt = time.time() - t0
            log.append({'start': k, 'exit': None, 'wall': dt, 'killed': True})
        used += dt
        k += 1
    out[fam] = {'seed': seed, 'calls': log, 'wall_used': used}


def main():
    ths = [threading.Thread(target=fam_loop, args=f) for f in FAMS]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    recs = []
    for fam, _ in FAMS:
        p = os.path.join(HERE, 'smoke', 'n28', fam, 'starts.jsonl')
        if os.path.exists(p):
            recs += [json.loads(l) for l in open(p)]
    s = {'tool': 'smoke/smoke_n28_v1.py', 'n': N, 'params': {'L0': L0, 'polishBelow': POLISH, 'slpBelow': SLP, 'retainThr': T_PREV, 'maxMin': 1500, 'maxEvals': None},
         'families': out, 'completed_starts': len(recs),
         'records': [{'family': r['family'], 'start': r['start'], 'ok': r['ok'], 'L_repaired': r.get('L_repaired'), 'L_slp': r.get('L_slp'), 'evals': r['evals'],
                      'minimizations': r['stats']['minimizations'], 'cpu_ms': r['cpu_ms'], 'slp_accepted': r.get('slp_accepted')} for r in recs],
         'cpu_seconds_completed': sum(r['cpu_ms'] for r in recs) / 1000,
         'wall_seconds_all_calls': sum(v['wall_used'] for v in out.values())}
    with open(os.path.join(HERE, 'smoke', 'smoke_n28_result_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(s, f, indent=1)
    print(json.dumps({k: s[k] for k in ('completed_starts', 'cpu_seconds_completed', 'wall_seconds_all_calls')}))
    for r in s['records']:
        print(r)


if __name__ == '__main__':
    main()
