"""retro control (c): typed E1, version control_c_typed_e1_v1.

E1 (the Bidwell / E1 packing at U) has algebraic, not rational, coordinates. It is therefore checked ONLY through
the K-checker teams/team-b/runs/20260923-01/rti/kfield.py (commit 2781838; imported read-only, bytecode writing
disabled so nothing is written into the rti directory):
  1. kfield.check_e1_exact(): exact admissibility of E1 in K = Q[t]/(P_t) (containment, 136 separated pairs);
  2. L_E1 = U exactly: the reference polynomial of reference_U.json evaluated at L_E1 in K is exactly zero, and L_E1
     lies in the isolating interval (exact sign tests), so L_E1 is THE root U named by reference_U.json;
  3. typing: the archived 60-digit decimal E1 data given to the rational verifier is INPUT_REJECTED (a
     rational-format rejection, exit 2), which is NOT a geometry failure; a rational verifier never sees E1 itself.
Usage (from retro/): python controls/control_c_typed_e1_v1.py -> controls/control_c_result_v1.json
"""
import hashlib, json, os, subprocess, sys, time
sys.dont_write_bytecode = True
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
RTI = os.path.join(REPO, 'teams', 'team-b', 'runs', '20260923-01', 'rti')
sys.path.insert(0, RTI)
import kfield  # noqa: E402


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def main():
    t0 = time.process_time()
    L, contacts = kfield.check_e1_exact(verbose=False)
    ref = json.load(open(os.path.join(HERE, 'inputs', 'reference_U.json')))
    coeffs = [Fr(c) for c in ref['coefficients_descending']]
    val = kfield.K.const(0)
    for c in coeffs:
        val = val * L + c
    root_zero = val.is_zero()
    lo, hi = (Fr(x) for x in ref['isolating_interval'])
    in_interval = (L - lo).sign() > 0 and (hi - L).sign() > 0
    # typing: decimal E1 data through the rational verifier
    arch = json.load(open(os.path.join(REPO, 'archive', 'legacy_workspace', 'candidate_data.json'), encoding='utf-8'))
    tmp = os.path.join(HERE, 'controls', 'control_c_e1_decimal_input.json')
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'L': str(arch['L']), 'squares': [{k: str(q[k]) for k in ('x', 'y', 'cos', 'sin')} for q in arch['squares']]}, f)
    p = subprocess.run([sys.executable, os.path.join(HERE, 'verify_rational_packing_n_v1.py'), tmp], capture_output=True, text=True)
    o = json.loads(p.stdout)
    ok = root_zero and in_interval and len(contacts) > 0 and p.returncode == 2 and o.get('geometry') == 'INPUT_REJECTED'
    res = {'control': 'c (typed E1 at U via the K-checker)', 'tool': 'controls/control_c_typed_e1_v1.py',
           'kfield': 'teams/team-b/runs/20260923-01/rti/kfield.py', 'kfield_sha256': sha(os.path.join(RTI, 'kfield.py')), 'kfield_commit': '2781838',
           'e1_admissible_in_K': True, 'n_contact_pairs': len(contacts), 'contacts': contacts, 'L_E1_float': float(L),
           'reference_polynomial_at_L_E1_is_exactly_zero': root_zero, 'L_E1_in_isolating_interval': in_interval,
           'conclusion_L_E1_equals_U': root_zero and in_interval,
           'decimal_E1_through_rational_verifier': {'exit': p.returncode, 'geometry': o.get('geometry'), 'error': o.get('error'),
                                                    'typing': 'rational-format rejection, not a geometry failure'},
           'PASS': ok, 'cpu_seconds': time.process_time() - t0}
    with open(os.path.join(HERE, 'controls', 'control_c_result_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: res[k] for k in ('PASS', 'n_contact_pairs', 'L_E1_float', 'conclusion_L_E1_equals_U', 'cpu_seconds')}))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
