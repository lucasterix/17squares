"""Benchmark-budget audit: recompute per-arm starts, CPU time (sum of per-record ms), per-start work counters
and U-level counts from the raw logs (floats; triage).  Writes budget_audit.json."""
import json, glob, statistics
from pathlib import Path
OBJ = Path(__file__).resolve().parent.parent / 'cons-infl'
UF = 4.675530093604551
ARMS = {
    'BASE': ['campaigns/BM1/base_uniform', 'campaigns/BM1/base_grid', 'campaigns/BM1/base_insert'],
    'GRv2_full': ['campaigns/BM1/gr_uniform', 'campaigns/BM1/gr_grid', 'campaigns/BM1/gr_insert'],
    'GRv4_full': ['campaigns/BM1v4/gr_uniform', 'campaigns/BM1v4/gr_grid', 'campaigns/BM1v4/gr_insert'],
    'GRv2_2s_b': ['campaigns/BM1/gr2s_b_uniform', 'campaigns/BM1/gr2s_b_grid', 'campaigns/BM1/gr2s_b_insert'],
    'GRv2_2s_wp': ['campaigns/BM1/gr2s_wp_r0', 'campaigns/BM1/gr2s_wp_r30', 'campaigns/BM1/gr2s_wp_r60'],
    'GRv4_2s_b': ['campaigns/BM1v4/gr2s_b_uniform', 'campaigns/BM1v4/gr2s_b_grid', 'campaigns/BM1v4/gr2s_b_insert'],
    'GRv4_2s_wp': ['campaigns/BM1v4/gr2s_wp_r0', 'campaigns/BM1v4/gr2s_wp_r30', 'campaigns/BM1v4/gr2s_wp_r60'],
    'GRv4_Na10k': ['campaigns/BM1v4/gr2sNa10k_wp_r0', 'campaigns/BM1v4/gr2sNa10k_wp_r10', 'campaigns/BM1v4/gr2sNa10k_wp_r20'],
    'C1v2_b': ['campaigns/C1/gr_s1701', 'campaigns/C1/gr_s1702', 'campaigns/C1/gr_s1703'],
    'C1v2_wp': ['campaigns/C1/wp_r0', 'campaigns/C1/wp_r30', 'campaigns/C1/wp_r60'],
    'C1v4_b': ['campaigns/C1v4/gr_s1701', 'campaigns/C1v4/gr_s1702', 'campaigns/C1v4/gr_s1703'],
    'C1v4_wp': ['campaigns/C1v4/wp_r0', 'campaigns/C1v4/wp_r30', 'campaigns/C1v4/wp_r60'],
    'C1v4_Na10k': ['campaigns/C1v4/wpNa10k_r0', 'campaigns/C1v4/wpNa10k_r10', 'campaigns/C1v4/wpNa10k_r20'],
}
out = {}
for arm, dirs in ARMS.items():
    ms = []; Lf = []; moves = 0; mins = 0; keys = set(); slpU = 0; slpN = 0; slp_ms = 0; starts = set()
    for d in dirs:
        f = OBJ / d / 'starts.jsonl'
        for l in f.read_text(encoding='utf-8').splitlines():
            r = json.loads(l)
            ms.append(r['ms']); Lf.append(r.get('L_repaired'))
            starts.add((r.get('seed'), r.get('family'), r.get('start')))
            c = r.get('counters') or {}
            moves += c.get('moves', 0)
            mins += (r.get('stats') or {}).get('minimizations', 0)
        s = OBJ / d / 'slp.jsonl'
        if s.exists():
            for l in s.read_text(encoding='utf-8').splitlines():
                r = json.loads(l); slpN += 1; slp_ms += r.get('ms', 0)
                if r['L_slp'] <= UF + 1e-9:
                    slpU += 1
    out[arm] = {'records': len(ms), 'distinct_(seed,family,start)': len(starts), 'cpu_h': sum(ms) / 3.6e6,
                'ms_mean': statistics.mean(ms), 'ms_median': statistics.median(ms),
                'best_L_repaired': min(x for x in Lf if x is not None),
                'raw_within_1e-4_of_U': sum(1 for x in Lf if x is not None and x <= UF + 1e-4),
                'rw_moves_total': moves, 'local_minimizations_total': mins,
                'slp_records': slpN, 'slp_cpu_h': slp_ms / 3.6e6, 'slp_U_level(<=U+1e-9)': slpU}
Path(Path(__file__).resolve().parent / 'budget_audit.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
for k, v in out.items():
    print(k, {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()})
