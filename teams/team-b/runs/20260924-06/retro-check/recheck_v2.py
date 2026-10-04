"""retro-check addendum v2: re-check of the retro D1-D5 repairs (CLARIFICATION_v2) and pins of PROPOSAL_NEXT_v1.

Read-only apart from writing recheck_result_v2.json next to this file. Uses git read-only commands (ls-tree, cat-file, show).
Rates are recomputed with fractions.Fraction from the frozen raw starts.jsonl records (the per-record 'ms'/'cpu_ms'
values are JSON numbers; they are converted exactly with Fraction(str(x))). The n = 17 U-level hit test is the float
criterion |L_slp - 4.67553009360455| <= 1e-9 used by recount_v1.py (discovery-level count, not a certificate).
usage (from the repository root or anywhere): python teams/team-b/runs/20260924-06/retro-check/recheck_v2.py
"""
import glob
import hashlib
import json
import os
import subprocess
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
RUN = 'teams/team-b/runs/20260924-06'
RETRO = os.path.join(ROOT, *RUN.split('/'), 'retro')
CMP1 = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260924-04', 'cons-obst', 'campaigns', 'CMP1')
FAMS = ('uniform', 'grid', 'insert')
out = {'tool': 'recheck_v2.py', 'label': 'verification/infrastructure; no s17 content'}


def git(*a):
    return subprocess.run(['git', '-C', ROOT] + list(a), capture_output=True, check=True).stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fsha(p):
    with open(p, 'rb') as f:
        return sha(f.read())


def blobsha(commit, path):
    try:
        return sha(git('show', commit + ':' + path))
    except subprocess.CalledProcessError:
        return None


# (2) every tracked retro and retro-check file at 2c9ec41a vs working copy; MANIFEST.json vs working copy
res2 = {}
for sub in ('retro', 'retro-check'):
    names = git('ls-tree', '-r', '--name-only', '2c9ec41a', '--', RUN + '/' + sub).decode().split('\n')
    names = [n for n in names if n]
    mism = []
    for n in names:
        b = blobsha('2c9ec41a', n)
        w = fsha(os.path.join(ROOT, *n.split('/')))
        if b != w:
            mism.append(n)
    res2[sub] = {'tracked_files': len(names), 'working_vs_blob_mismatch': mism}
man = json.load(open(os.path.join(RETRO, 'MANIFEST.json'), encoding='utf-8'))
mm = [e['path'] for e in man['files'] if fsha(os.path.join(RETRO, *e['path'].split('/'))) != e['sha256']]
res2['retro_MANIFEST'] = {'entries': len(man['files']), 'mismatch': mm}
untracked = git('status', '--porcelain', '--', RUN).decode().split('\n')
res2['status_porcelain'] = [u for u in untracked if u]
out['frozen_unchanged'] = res2

# CLARIFICATION_v2 hash table
table = {
    'retro/SOURCES.md': 'b09043adc4665213cad20880604a9a849b0fda95496531cdf3077c1f34127747',
    'retro/sources_pins.json': '7058d1fa39d664955386b892bd589e5fedd0ea5e9a764d5f6309df5878100433',
    'retro/prereg.json': '8d1c6eafa04f0baa3b91c6cc46207987742fa60bbf8367c62b0c1a4b0872ff6b',
    'retro/cpu_ledger.json': 'e0edeee32dd800bced9cb5d4420558c622e03eacf09406e91d5950b399adab9b',
    'retro/MANIFEST.json': 'aec89bcbb19b6bd389c60fe1038d03f490c9d2bdf9410c48a7046c01bc3125f9',
    'retro/REPORT.md': 'bcf9d3f05f36d3340700898854ec38c05fea6944dc4a8ee9b73a36ba2f80c326',
    'retro/campaign_v1.py': '59236ab43d07ed9d81405c47e4c3dcda5d7e653ff1cbd7abd941635be50626ba',
    'retro/campaign_v2.py': '0c0f7aeca346eeee612717a92478e806124f2b591cb742b4661ff6202a1b2155',
    'retro/runs/n28/pins.json': '5f103e00614498f163815687ef70b4fa32fae408c87b5536c807b15d17866fb8',
    'retro/runs/n28/campaign_record.json': 'bca78caceb37fc46a08c74688f0361d94fe52ceb21cea5152fefaf37866ddc42',
    'retro/runs/n29/pins.json': '2de1fe3c4f776b7b8d7705995c2a966690a32263a1127fa1d368fcd7b8af4c98',
    'retro/runs/n29/campaign_record.json': '482c429b475fb29829ce97feeb12aa36ab92c144332eb0801f3dd345a0a59549',
    'retro/runs/n29/analysis_v1.json': '5d4babe9b5646414e58bdf66fce8338ac3f2b9511cb960e7578104918fb31f95',
    'retro/runs/n28/analysis_v1.json': '24afffb78010366a1fe339efd901216c92edf14ae55db6e9b13a27cbf2bcd44d',
    'retro/exact_admit_n_v2.py': '960eb2a2d8d6a9b40e79df42120cb9a3402d366ce6343aa29be713f63c8e1499',
    'retro/verify_rational_packing_n_v2.py': '4ff5818475863bd0e4215d1b139aa4a8f3a64f554bc45e035e29078d0fd3e5c4',
    'retro/exact/n28/INDEX.json': '7ed02a96120a713d9f871b173ac60e9188271e6c0392a5cbe0f92c133ced906c',
    'retro/exact/n29/INDEX.json': '7aaad755f46262c078e683dc69d458b86900474cf2e2006918378edd2455270a',
    'retro/exact/n28/n28_uniform_s2801_k11_slp_decision.json': 'eac9f9e546ebf8b4d3272cced6bd0fc4e7cf152d58e02e637f8fb2c4aae27b1e',
    'retro/runs/n28/uniform/retained/FROZEN/n28_uniform_s2801_k11_slp.json': '3a09bb3a115ce45b7f2bfec99949b253d7f60ae3eb795cff199535b7f5530154',
    'retro/exact/n28/n28_uniform_s2801_k11_slp_raw_exact.json': 'bb7f416d04f1f8cfa5e6988842897dca7128238bdbe2ddc1e6eefb705de3a35b',
    'retro/smoke/smoke_n28_result_v1.json': '2be21381b8ad00be0ce3086bbd341d45cebb25265200c333388f3606d4c3cc47',
    'retro/controls/control_a_result_v1.json': 'cc3c48449dfd38b9a8043f74cd6af5f2cfd5c52d1ca971e5f5f1a85c9035c968',
    'retro-check/recount_result_v1.json': 'b24131d797e0d9bb04e6bc74b8807618f2307cf37f1a05a33cf761bccd0d5fd4',
    'retro-check/CHECK.md': '138cf2dd85e4bee9c506565e6347b4c76a606cac4f4d3f4e6e4e263344984d4d',
}
tab = {}
mentry = {e['path']: e for e in man['files']}
for p, h in table.items():
    full = RUN + '/' + p
    w = fsha(os.path.join(ROOT, *full.split('/')))
    b = blobsha('2c9ec41a', full)
    me = mentry.get(p[len('retro/'):]) if p.startswith('retro/') else None
    tab[p] = {'claimed_eq_working': w == h, 'claimed_eq_blob_2c9ec41a': b == h,
              'manifest': None if me is None else me['sha256'] == h}
cmp1 = 'teams/team-b/runs/20260924-04/cons-obst/campaigns/CMP1/campaign.json'
tab['CMP1/campaign.json@e51c611d'] = {'claimed_eq_blob': blobsha('e51c611d', cmp1) == 'fe75afe89515c89df6afe81eefe00d29b7045ec8b70aac3ba8d4aa7b906cf001',
                                      'claimed_eq_working': fsha(os.path.join(ROOT, *cmp1.split('/'))) == 'fe75afe89515c89df6afe81eefe00d29b7045ec8b70aac3ba8d4aa7b906cf001'}
out['clarification_hash_table'] = tab
out['campaign_v2'] = {'bytes': os.path.getsize(os.path.join(RETRO, 'campaign_v2.py')),
                      'manifest_entry': mentry.get('campaign_v2.py')}

# D1
led = json.load(open(os.path.join(RETRO, 'cpu_ledger.json'), encoding='utf-8'))
items = led['items']
k = next(i for i, it in enumerate(items) if it['item'].startswith('n29 campaign'))
before = sum(F(str(it['cpu_s'])) for it in items[:k])
rec29 = json.load(open(os.path.join(RETRO, 'runs', 'n29', 'campaign_record.json'), encoding='utf-8'))
idx29 = json.load(open(os.path.join(RETRO, 'exact', 'n29', 'INDEX.json'), encoding='utf-8'))
sources_md = open(os.path.join(RETRO, 'SOURCES.md'), encoding='utf-8').read()
spins = json.load(open(os.path.join(RETRO, 'sources_pins.json'), encoding='utf-8'))
pins29 = json.load(open(os.path.join(RETRO, 'runs', 'n29', 'pins.json'), encoding='utf-8'))
out['D1'] = {'items_before_n29': k, 'sum_before_n29_exact': str(before), 'sum_float': float(before),
             'ledger_total_before_n29': led['total_before_n29_cpu_s'], 'le_7200': before <= 7200,
             'n29_record_tool': rec29.get('tool'), 'n29_condition_used': rec29.get('n29_condition_used'),
             'n29_campaign_cpu_s': rec29.get('campaign_cpu_s'),
             'n29_index': {x: idx29.get(x) for x in ('n_items', 'n_decided', 'n_HIT', 'n_REDISCOVERY')},
             'dropped_in_SOURCES_md': 'dropped' in sources_md,
             'dropped_in_sources_pins': 'dropped' in json.dumps(spins),
             '5.934+_in_SOURCES_md': '5.934+' in sources_md}
# D2
fs = pins29.get('files_sha256', {})
out['D2'] = {'n29_pins_names_campaign_v1': any('campaign_v1' in x for x in fs),
             'n29_pins_names_campaign_v2': any('campaign_v2' in x for x in fs),
             'n29_pins_campaign_v1_sha': {x: v for x, v in fs.items() if 'campaign' in x},
             'n28_record_tool': json.load(open(os.path.join(RETRO, 'runs', 'n28', 'campaign_record.json'), encoding='utf-8')).get('tool')}
# D3: decision files labelled 'repaired' although the source is an *_slp.json retained file
mis = []
for inst in ('n28', 'n29'):
    for p in sorted(glob.glob(os.path.join(RETRO, 'exact', inst, '*_decision.json'))):
        d = json.load(open(p, encoding='utf-8'))
        src = d.get('source', '')
        if d.get('stage') == 'repaired' and src.endswith('_slp.json'):
            s = json.load(open(os.path.join(RETRO, *src.split('/')), encoding='utf-8')) if os.path.exists(os.path.join(RETRO, *src.split('/'))) else {}
            mis.append({'decision': os.path.basename(p), 'src_stage': s.get('stage'),
                        'float_L_eq_src_L_float': d.get('float_L') == s.get('L_float') if s else None,
                        'src_sha_match': (d.get('source_sha256') == fsha(os.path.join(RETRO, *src.split('/')))) if s else None})
out['D3'] = {'count': len(mis), 'files': mis}

# D4: exact recomputation from raw records


def load(ps):
    rows = []
    for p in ps:
        with open(p, encoding='utf-8') as f:
            rows += [json.loads(line) for line in f if line.strip()]
    return rows


def S(rows, key):
    return sum(F(str(r[key])) for r in rows) if all(key in r for r in rows) else None


r17 = load([os.path.join(CMP1, f, 'starts.jsonl') for f in FAMS])
r28 = load([os.path.join(RETRO, 'runs', 'n28', f, 'starts.jsonl') for f in FAMS])
r29 = load([os.path.join(RETRO, 'runs', 'n29', f, 'starts.jsonl') for f in FAMS])
rsm = load([os.path.join(RETRO, 'smoke', 'n28', f, 'starts.jsonl') for f in FAMS])
rca = load(sorted(glob.glob(os.path.join(RETRO, 'controls', 'control_a_runs', '*', 'starts.jsonl'))))
hits17 = sum(1 for r in r17 if r.get('L_slp') is not None and abs(r['L_slp'] - 4.67553009360455) <= 1e-9)
k28 = 1
w17, w28, c28 = S(r17, 'ms'), S(r28, 'ms'), S(r28, 'cpu_ms')
H = F(3600000)
rate17_wall = hits17 * H / w17
rate28_wall = k28 * H / w28
rate28_cpu = k28 * H / c28
e17, e28 = sum(r['evals'] for r in r17), sum(r['evals'] for r in r28)
cpe_sm = S(rsm, 'cpu_ms') / sum(r['evals'] for r in rsm)
cpe_ca = S(rca, 'cpu_ms') / sum(r['evals'] for r in rca)
w_cpu = cpe_sm / cpe_ca
R17 = F(hits17, e17)


def norm(w):
    return (F(k28, e28) / w) / R17


d4 = {'n17': {'starts': len(r17), 'hits': hits17, 'evals': e17, 'sum_ms': str(w17), 'has_cpu_ms': S(r17, 'cpu_ms') is not None},
      'n28': {'starts': len(r28), 'evals': e28, 'sum_ms': str(w28), 'sum_cpu_ms': str(c28)},
      'n29': {'starts': len(r29), 'evals': sum(r['evals'] for r in r29), 'sum_cpu_ms': str(S(r29, 'cpu_ms'))},
      'smoke': {'starts': len(rsm), 'cpu_ms': str(S(rsm, 'cpu_ms')), 'evals': sum(r['evals'] for r in rsm)},
      'control_a': {'starts': len(rca), 'cpu_ms': str(S(rca, 'cpu_ms')), 'evals': sum(r['evals'] for r in rca), 'wall_ms': str(S(rca, 'ms'))},
      'rate17_per_summed_wall_h': float(rate17_wall), 'rate28_per_summed_wall_h': float(rate28_wall),
      'ratio_wall': float(rate28_wall / rate17_wall), 'rate28_per_cpu_h': float(rate28_cpu),
      'mixed_unit_ratio_cpu28_over_wall17': float(rate28_cpu / rate17_wall),
      'w_cpu_unrounded': float(w_cpu), 'norm_w_2.28': float(norm(F(228, 100))), 'norm_w_unrounded': float(norm(w_cpu)),
      'norm_w_pair_378_136': float(norm(F(378, 136))),
      'rho_control_a_cpu_over_wall': float(S(rca, 'cpu_ms') / S(rca, 'ms')),
      'est17_per_cpu_h': float(hits17 * H / (w17 * S(rca, 'cpu_ms') / S(rca, 'ms')))}
d4['est_ratio'] = d4['rate28_per_cpu_h'] / d4['est17_per_cpu_h']
d4['goebel28_starts_float'] = sum(1 for r in r28 if abs((r['L_slp'] if r.get('L_slp') is not None else r['L_repaired']) - 5.82842712474619) <= 1e-9)
out['D4'] = d4
prod = json.load(open(os.path.join(RETRO, 'rates_recompute_v2.json'), encoding='utf-8'))
out['D4_producer_json_agrees'] = {
    'wall17': abs(prod['rates_summed_wall_clock_hour']['n17_CMP1_U_level_per_summed_wall_hour'] - d4['rate17_per_summed_wall_h']) < 1e-9,
    'wall28': abs(prod['rates_summed_wall_clock_hour']['n28_HIT_per_summed_wall_hour'] - d4['rate28_per_summed_wall_h']) < 1e-12,
    'cpu28': abs(prod['rates_cpu_hour']['n28_HIT_per_cpu_hour'] - d4['rate28_per_cpu_h']) < 1e-12,
    'w_unrounded': abs(prod['weights_and_normalised_rates']['w_cpu_smoke_vs_control_a_unrounded'] - d4['w_cpu_unrounded']) < 1e-12,
    'norm228': abs(prod['weights_and_normalised_rates']['normalised_with_w_2.28'] - d4['norm_w_2.28']) < 1e-12,
    'inputs_sha_ok': all(fsha(os.path.normpath(os.path.join(RETRO, *p.split('/')))) == h for p, h in prod['inputs_sha256'].items())}

# producer's new files
newf = {'rates_recompute_v2.py': '2bbc67c489525ed69520f5a31865efd888235c50bb477760e7fba3b4dce1f369',
        'rates_recompute_v2.json': '71fdf0f83079eb7a2f66a714bce4bb8bf5aa2eb2f509277cf575eba4e2d68006',
        'checkpoint_v2.json': 'be5f01faa7391755a0e240976e9a8e1aed8361a75d8951f708f8c51ba8df9e40'}
out['producer_new_files'] = {p: fsha(os.path.join(RETRO, p)) == h for p, h in newf.items()}

# (3) proposal pins
pp = {}
W = 'research/master/joint-model-20260924/WITNESS_SIMPLE.json'
pp['W@1a66aa9b'] = blobsha('1a66aa9b', W) == '1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628'
pp['W_iface@9ac34c76'] = blobsha('9ac34c76', 'teams/team-b/runs/20260924-07/iface/inputs/WITNESS_SIMPLE.json') == '1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628'
E1V = 'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'
pp['E1V_working'] = fsha(os.path.join(ROOT, *E1V.split('/')))
pp['E1V_blob_HEAD'] = blobsha('HEAD', E1V)
pp['E1V_claim'] = '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'
CORE = 'teams/team-b/runs/20260924-04/cons-obst/lib/core_v1.js'
pp['core_working'] = fsha(os.path.join(ROOT, *CORE.split('/'))) == 'd517369f6d942c49c463112546a7c7ae279628c89e3a3fd84d8a8171eb4257ce'
pp['core_blob_HEAD'] = blobsha('HEAD', CORE) == 'd517369f6d942c49c463112546a7c7ae279628c89e3a3fd84d8a8171eb4257ce'
for f, pre in (('slp_polish_n_v1.js', '3c0fdfa3'), ('retain_n_v1.js', '981f2f14'), ('retro_search_v1.js', '0becbff9'),
               ('exact_admit_n_v2.py', '960eb2a2')):
    pp[f] = fsha(os.path.join(RETRO, f)).startswith(pre)
pp['master_verifier@00050cfb'] = (blobsha('00050cfb', 'research/master/open-search-20260923/verify_rational_packing.py') or '')[:8]
pp['reference_U@00050cfb'] = (blobsha('00050cfb', 'research/master/open-search-20260923/reference_U.json') or '')[:8]
pp['retro_inputs_reference_U_eq_master'] = fsha(os.path.join(RETRO, 'inputs', 'reference_U.json')) == blobsha('00050cfb', 'research/master/open-search-20260923/reference_U.json')
a = blobsha('dad9678a', 'teams/team-a/runs/20260923-03/resolve/adversary-admit-f0/repaired/admit_indep_R2.py') or ''
pp['admit_indep_R2@dad9678a'] = a[:8] + '...' + a[-4:]
pp['kfield@2781838_exists'] = blobsha('2781838', 'teams/team-b/runs/20260923-01/rti/kfield.py') is not None
pp['short_neighbour_v2_ADMISSION@origin/main'] = blobsha('origin/main', 'research/master/short-neighbour-v2-20260924/ADMISSION.md') is not None
pp['short_neighbour_v2_ADMISSION@1a66aa9b'] = blobsha('1a66aa9b', 'research/master/short-neighbour-v2-20260924/ADMISSION.md') is not None
pp['short_neighbour_REPORT@ff414b7f'] = blobsha('ff414b7f', 'research/master/short-neighbour-20260924/REPORT.md') is not None
pp['CONSTRUCTION_RULES_v2'] = os.path.exists(os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260923-02', 'CONSTRUCTION_RULES_v2.md'))
out['proposal_pins'] = pp
# nothing run: no new SN-REDOCK code or run directories anywhere in the working tree
hits = []
for pat in ('**/sn_redock*', '**/sn-redock*', '**/retro_search_v2.js'):
    hits += glob.glob(os.path.join(ROOT, 'teams', pat), recursive=True)
out['proposal_nothing_run'] = {'sn_redock_or_retro_search_v2_files': [os.path.relpath(h, ROOT).replace(os.sep, '/') for h in hits]}

with open(os.path.join(HERE, 'recheck_result_v2.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print(json.dumps(out, indent=1)[:12000])
