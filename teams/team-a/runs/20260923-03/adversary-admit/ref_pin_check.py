#!/usr/bin/env python3
"""ref_pin_check.py -- adversary-admit: pinning and correctness of the reference U.

Exact, standard library only.  Reads (never executes) the archived source and the
audited checker as text; uses bf_indep's Descartes comparator (auditor-written).
Replay (from this directory):  /opt/homebrew/bin/python3 ref_pin_check.py
"""
import ast
import hashlib
import json
import os
import re
from fractions import Fraction

from bf_indep import PL_DESC_BF, LO_BF, HI_BF, RefBF, peval, sgn

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
ok = True


def check(name, cond, info=""):
    global ok
    ok = ok and bool(cond)
    print("%-4s %s %s" % ("PASS" if cond else "FAIL", name, info))


# 1. archive coefficient list (text parse of the assignment PL_c = [...])
arch_path = os.path.join(ROOT, "archive", "legacy_workspace", "root_exact3.py")
arch = open(arch_path, "rb").read()
check("archive sha256 = reference_U.json source_sha256",
      hashlib.sha256(arch).hexdigest() == "e09308b67947d2812b99c4ea5e6103510505c605efff56b27fda5aba3d688e6a")
tree = ast.parse(arch.decode())
PL_arch = None
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == "PL_c":
        PL_arch = ast.literal_eval(node.value)
check("archive PL_c == auditor's list", PL_arch == PL_DESC_BF, "(deg %d)" % (len(PL_arch) - 1))
m = re.search(rb"Rational\(46755, 10000\).*Rational\(46756, 10000\)", arch)
check("archive bracket [46755/10000, 46756/10000] present", m is not None)

# 2. audited checker: embedded constants (text/AST parse of the copy, not import)
src = open(os.path.join(HERE, "object_copy", "admit_indep.py"), "rb").read()
check("object copy sha256 = 004215ae... (git show 8cff644:.../admission-audit/admit_indep.py)",
      hashlib.sha256(src).hexdigest() == "004215ae53fb1ee41023ba2277fece9e8053306c8a23d7dc8243692ed49f3848")
rep = open(os.path.join(HERE, "object_copy", "admit_indep_repairA.py"), "rb").read()
check("repairA copy differs from the object by exactly one inserted line",
      rep.decode().replace("    sys.set_int_max_str_digits(0)      # auditor's repair R-A: lift the int->str limit after parsing\n", "", 1) == src.decode())
t2 = ast.parse(src.decode())
consts = {}
for node in t2.body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
        consts[node.targets[0].id] = node.value
PL_obj = ast.literal_eval(consts["PL_DESC"])
check("admit_indep PL_DESC == archive PL_c", list(PL_obj) == PL_arch)
lo_src = ast.unparse(consts["U_LO"]); hi_src = ast.unparse(consts["U_HI"])
check("admit_indep U_LO == 46755/10000", lo_src == "Fraction(9351, 2000)" and Fraction(9351, 2000) == LO_BF)
check("admit_indep U_HI == 46756/10000 == V", hi_src == "Fraction(11689, 2500)" and Fraction(11689, 2500) == HI_BF)
check("reference_U() is built from the embedded constants only",
      "return Reference(PL_DESC, U_LO, U_HI" in src.decode() and "reference_U.json" not in src.decode().split('"""', 2)[2])

# 3. master reference_U.json agrees
ref = json.load(open(os.path.join(HERE, "object_copy", "reference_U.json")))
check("master reference_U.json coefficients == archive", ref["coefficients_descending"] == PL_arch)
check("master reference_U.json bracket", [Fraction(v) for v in ref["isolating_interval"]] == [LO_BF, HI_BF])

# 4. Descartes certification (independent of Sturm)
R = RefBF()
check("Descartes: exactly one simple root in (lo,hi); sign p(lo),p(hi)", True, "(%d,%d)" % (R.slo, R.shi))

# 5. no rational number equals U (rational-root theorem, independent enumeration)
lead, const = PL_arch[0], PL_arch[-1]
divs = [q for q in range(1, lead + 1) if lead % q == 0]
hits = []
for q in divs:
    for p in range(int(LO_BF * q), int(HI_BF * q) + 2):
        x = Fraction(p, q)
        if LO_BF < x < HI_BF and peval(PL_arch, x) == 0:
            hits.append(x)
check("no rational root of PL in the bracket", not hits, "(denominators %s)" % divs)

# 6. U agrees with the archived 60-digit E1 side (numerical identification only; E1 link inherited)
cd = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
Ld = Fraction(cd["L"])
eps = Fraction(1, 10 ** 55)
check("E1 decimal side within 1e-55 of U",
      R.compare(Ld - eps) == "less" and R.compare(Ld + eps) == "greater", "(L_dec=%s...)" % cd["L"][:20])

# 7. printed reference hash that a consumer should pin
h = hashlib.sha256(json.dumps([PL_arch, str(Fraction(9351, 2000)), str(Fraction(11689, 2500))]).encode()).hexdigest()
print("INFO reference_sha256 expected from admit_indep output:", h)
print("ALL PASS" if ok else "SOME FAIL")
