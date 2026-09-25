"""Shared helpers for the SN-REDOCK Stage-0 controls, version control_common_v1 (standard library only)."""
import hashlib, json, math, os, subprocess, sys, time
sys.dont_write_bytecode = True  # keep pinned directories free of __pycache__
from fractions import Fraction as F

CONTROLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CONTROLS)
sys.path.insert(0, ROOT)

M2 = [[0, 3, 4, 5, 7, 8, 13], [1], [2, 6, 9, 15], [10], [11, 12, 16], [14]]
W_OVERLAPS = sorted([[0, 10], [0, 14], [1, 7], [3, 6], [3, 15], [4, 16], [7, 10], [7, 15], [9, 13], [12, 13]])
PINNED = {
    'inputs/e1_rational_at_V.json': '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70',
    'inputs/WITNESS_SIMPLE.json': '1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628',
    'inputs/master/CLASS_INVARIANCE_CHECK.json': '8861bb7f31a1269ffae39cd2988ff15cb4f79effad4781d695c4ecd923247a82',
    'inputs/sac17_choice_minus.json': 'fd44a492783a7b32074b899b0e5d1e1ace74f402c13a783bf6760a5350bbf79b',
    'inputs/sac17_choice_plus.json': '30899520363c2a1499e4868b086f1a29286e996ba52141a749f9c398ff6d2326',
    'inputs/SAC17_POSES.json': 'd8223b645c64e4d0a77203fb4222e47485cdb0da20d73bf14286acf7e333834f',
    'inputs/core_v1.js': 'd517369f6d942c49c463112546a7c7ae279628c89e3a3fd84d8a8171eb4257ce',
}
SEARCH_L = '4.675599'


def p(rel):
    return os.path.join(ROOT, *rel.split('/'))


def sha_file(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_pinned(rel):
    raw = open(p(rel), 'rb').read()
    if rel in PINNED and hashlib.sha256(raw).hexdigest() != PINNED[rel]:
        raise ValueError('pinned input changed: ' + rel)
    return json.loads(raw)


def write_result(path, obj):
    """Result files are write-once (Stage 0 runs once per ledger)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=1)
        f.write('\n')
    return sha_file(path)


def float_poses_from_exact(rows):
    """Exact (x, y, cos, sin) -> engine-format strings (x, y, theta) with repr() round-trip doubles."""
    return [[repr(float(x)), repr(float(y)), repr(math.atan2(float(s), float(c)))] for (x, y, c, s) in rows]


def node(args, timeout=600):
    r = subprocess.run(['node'] + args, capture_output=True, text=True, cwd=ROOT, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError('node failed: ' + r.stderr[-2000:])
    return r.stdout


def core_energy(L, cases, workdir, tag):
    """Energy of float poses with the unchanged core only (separate node process). cases: list of expanded pose lists."""
    os.makedirs(workdir, exist_ok=True)
    inp = os.path.join(workdir, f'{tag}_core_in.json')
    out = os.path.join(workdir, f'{tag}_core_out.json')
    with open(inp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'L': L, 'cases': [{'expanded': c} for c in cases]}, f)
    node([os.path.join(CONTROLS, 'core_energy_only_v1.js'), inp, out])
    return json.load(open(out))['results']


def synthetic_record(rid, L, expanded, rigid_zero, note):
    """A control record of schema sn_redock_record_v1 (synthetic_control = true); never counted by the controller."""
    return {'schema': 'sn_redock_record_v1', 'synthetic_control': True, 'note': note,
            'job': {'id': rid, 'stage': 'stage0-control', 'arm': 'synthetic', 'L': L, 'seed_source': 'none (synthetic control)'},
            'rigid_zero_overlap': rigid_zero,
            'best': {'expanded': expanded},
            'config_for_admission': {'L': L, 'squares': [{'x': x, 'y': y, 'theta': t} for x, y, t in expanded]}}


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=1)
        f.write('\n')
    return sha_file(path)


class Timer:
    def __init__(self):
        self.t0 = time.process_time()
        self.w0 = time.monotonic()

    def done(self):
        return {'cpu_s_self': time.process_time() - self.t0, 'wall_s': time.monotonic() - self.w0,
                'note': 'self CPU only; subprocess CPU is in the controller job accounting (ledger task_end)'}
