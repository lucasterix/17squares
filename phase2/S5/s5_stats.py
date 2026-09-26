#!/usr/bin/env python3
"""S5 (phase 2): final statistics of campaign C (read-only on phase1/C).

Outputs (to phase2/S5/): s5_stats.json and s5_stats.md
  - p17 per (tag, engine, mode) and overall, Wilson 95% intervals, CPU per E1 hit
  - endpoint level frequencies (species = basin level), Good-Turing unseen mass N1/N, Chao1 richness
  - detection bound (rule of three) for a basin never seen
  - U interval of admit.py (repo tex, 60 digits) checked against phase1/shared/e1_exact.json
All numbers are FLOAT statistics about this engine/move set; nothing here is a bound on s17.
"""
import collections
import glob
import json
import math
import os
from fractions import Fraction as F

C = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C'
OUT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S5'
E1X = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'
U = 4.675530093604551
LB = 4.677648294965133


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float('nan'), float('nan'))
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (c - h, c + h)


def species_key(r):
    """Basin level of an endpoint. Polished endpoints: L to 1e-7. Unpolished (coarse-duplicate, Lsq only):
    snapped to a polished level within 2e-5 if one exists (E1/Burns squeezes sit <= 1e-5 above), else Lsq to 1e-4."""
    if 'Lpol' in r:
        return ('pol', round(r['Lpol'], 7))
    return ('sq', round(r.get('Lsq', 9.0), 4))


rows = []
for f in sorted(glob.glob(C + '/runs/camp17*_w*.jsonl')):
    if f.endswith('_path.jsonl'):
        continue
    tag = os.path.basename(f).split('_w')[0]
    for line in open(f):
        try:
            r = json.loads(line)
        except Exception:
            continue
        r['_tag'] = tag
        rows.append(r)

N = len(rows)
hits = sum(1 for r in rows if r.get('hit'))
cpu = sum(r.get('cpu', 0.0) for r in rows)

grp = collections.defaultdict(lambda: [0, 0, 0.0])
for r in rows:
    k = (r['_tag'], r.get('engine', '?'), r.get('mode', '?'))
    g = grp[k]
    g[0] += 1
    g[1] += 1 if r.get('hit') else 0
    g[2] += r.get('cpu', 0.0)
by_engine = collections.defaultdict(lambda: [0, 0, 0.0])
for (tag, eng, mode), (n, k, c) in grp.items():
    e = by_engine[eng]
    e[0] += n
    e[1] += k
    e[2] += c

# species: polished levels; unpolished endpoints are snapped to the nearest polished level within 2e-5
pol_levels = sorted(set(round(r['Lpol'], 7) for r in rows if 'Lpol' in r))


def snap(L):
    best = None
    for p in pol_levels:
        if -1e-9 <= L - p <= 2e-5 and (best is None or L - p < L - best):
            best = p
    return best


spec = collections.Counter()
unsnapped = 0
for r in rows:
    if 'Lpol' in r:
        spec[round(r['Lpol'], 7)] += 1
    else:
        L = r.get('Lsq', 9.0)
        s = snap(L)
        if s is None:
            unsnapped += 1
            spec[('sq', round(L, 4))] += 1
        else:
            spec[s] += 1

gspec = collections.Counter((round(r['Lpol'], 7), r.get('graph')) for r in rows if 'Lpol' in r)
gff = collections.Counter(gspec.values())
g_N1, g_N2, g_S = gff.get(1, 0), gff.get(2, 0), len(gspec)
g_npol = sum(gspec.values())
g_chao1 = g_S + (g_N1 * g_N1 / (2 * g_N2) if g_N2 > 0 else g_N1 * (g_N1 - 1) / 2)
freq_of_freq = collections.Counter(spec.values())
N1 = freq_of_freq.get(1, 0)
N2 = freq_of_freq.get(2, 0)
S_obs = len(spec)
good_turing_unseen = N1 / N if N else float('nan')
chao1 = S_obs + (N1 * N1 / (2 * N2) if N2 > 0 else N1 * (N1 - 1) / 2)
below470 = sorted(((k, v) for k, v in spec.items() if isinstance(k, float) and k < 4.70), key=lambda kv: kv[0])
below_U = [k for k in spec if isinstance(k, float) and k < U - 1e-9]

# U interval cross-check: admit.py (repo tex) vs e1_exact.json
U_LO_admit = F(4675530093604550951634111270483146648767, 10 ** 39)
U_HI_admit = U_LO_admit + F(1, 10 ** 39)
e1 = json.load(open(E1X))
ui = e1['U_isolating_interval']


def tofrac(x):
    if isinstance(x, (list, tuple)) and len(x) == 2 and all(isinstance(y, int) for y in x):
        return F(x[0], x[1])
    if isinstance(x, str):
        if '/' in x:
            a, b = x.split('/')
            return F(int(a), int(b))
        return F(x)
    if isinstance(x, dict) and 'num' in x:
        return F(int(x['num']), int(x['den']))
    return F(str(x))


try:
    if isinstance(ui, dict):
        lo = tofrac(ui.get('lo', ui.get('low')))
        hi = tofrac(ui.get('hi', ui.get('high')))
    else:
        lo, hi = tofrac(ui[0]), tofrac(ui[1])
    u_check = dict(e1_width=float(hi - lo), admit_width=float(U_HI_admit - U_LO_admit),
                   admit_interval_contains_e1_interval=(U_LO_admit <= lo and hi <= U_HI_admit),
                   e1_interval_contains_admit_interval=(lo <= U_LO_admit and U_HI_admit <= hi))
except Exception as ex:  # report, do not guess
    u_check = dict(error=repr(ex), raw=str(ui)[:300])

res = dict(
    chains=N, e1_hits=hits, p17=hits / N if N else None, p17_wilson95=wilson(hits, N),
    cpu_h=cpu / 3600, cpu_s_per_hit=cpu / max(hits, 1),
    by_engine={e: dict(chains=n, hits=k, p=k / n, wilson95=wilson(k, n), cpu_s_per_hit=c / max(k, 1))
               for e, (n, k, c) in sorted(by_engine.items())},
    by_group=[dict(tag=t, engine=e, mode=m, chains=n, hits=k, p=k / n, wilson95=wilson(k, n))
              for (t, e, m), (n, k, c) in sorted(grp.items())],
    species_observed=S_obs, singletons_N1=N1, doubletons_N2=N2,
    good_turing_unseen_mass=good_turing_unseen, chao1_richness=chao1,
    unsnapped_unpolished_endpoints=unsnapped,
    graph_species=dict(polished_endpoints=g_npol, observed=g_S, N1=g_N1, N2=g_N2,
                       good_turing_unseen_mass=(g_N1 / g_npol if g_npol else None), chao1=g_chao1),
    rule_of_three_detection_bound=3 / N if N else None,
    levels_below_4p70=[(k, v) for k, v in below470],
    endpoints_below_U=below_U,
    U_interval_check=u_check,
)
os.makedirs(OUT, exist_ok=True)
json.dump(res, open(os.path.join(OUT, 's5_stats.json'), 'w'), indent=1, default=str)
md = ['# S5 statistics of campaign C (FLOAT; engine- and move-set-specific)', '',
      f'- chains {N}, E1 hits {hits}, p17 = {res["p17"]:.4f}, Wilson 95% [{res["p17_wilson95"][0]:.4f}, {res["p17_wilson95"][1]:.4f}]',
      f'- CPU {res["cpu_h"]:.1f} h in chains, {res["cpu_s_per_hit"]:.0f} CPU-s per E1 hit',
      f'- species (basin levels) observed {S_obs}; singletons N1 = {N1}, doubletons N2 = {N2}',
      f'- Good-Turing unseen endpoint mass N1/N = {good_turing_unseen:.2e}; Chao1 richness {chao1:.1f}',
      f'- contact-graph species among {g_npol} polished endpoints: {g_S} observed, N1 = {g_N1}, N2 = {g_N2}, Good-Turing unseen mass {g_N1 / max(g_npol, 1):.2e}, Chao1 {g_chao1:.1f}',
      f'- rule of three: a basin never seen has per-chain endpoint probability < {3 / N:.2e} with 95% confidence (independent chains)',
      f'- endpoints below U - 1e-9: {len(below_U)}',
      f'- U interval check: {u_check}', '', '## per engine', '']
for e, d in res['by_engine'].items():
    md.append(f'- {e}: {d["chains"]} chains, {d["hits"]} hits, p = {d["p"]:.4f} [{d["wilson95"][0]:.4f}, {d["wilson95"][1]:.4f}], {d["cpu_s_per_hit"]:.0f} s/hit')
md += ['', '## endpoint levels below 4.70', '']
for k, v in below470:
    md.append(f'- {k:.7f}: {v}')
open(os.path.join(OUT, 's5_stats.md'), 'w').write('\n'.join(md) + '\n')
print('\n'.join(md[:12]))
