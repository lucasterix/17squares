"""xc_robustness.py -- exact combinatorial check of the robustness table (Section 10) of FIFTEEN_CORE_CLOSURE.tex.

The dependency sets below are this auditor's own reading of the sources (JX.md sec. 0-3, JOINT_BUDGET.md
sec. 1-3, CORE_PLUS.md sec. 6.1/9/10, SAME_CELL.tex sec. 1, TOKEN_STRUCTURE.tex); they agree with the TeX
table mark for mark (checked below).  A route survives a set of failed dependencies iff it uses none of them.
Outputs: survivors of every single failure, and ALL minimal failure pairs that break every route, compared with
the TeX's list "{SC1,STRUCT}, {SC1,R}, {SC1,T1}, {SC1,Route I analysis}, {SC1,X-mode certificates}".
Expected final line: XC-ROBUSTNESS DONE.
"""
import itertools, json

SHARED = {"TKPG", "TA1"}
ROUTES = {
    "I-X": {"TKPG", "TA1", "STRUCT", "R", "T1", "RI-analysis", "RI-certs-X"},
    "I-R": {"TKPG", "TA1", "SC1", "R", "T1", "RI-analysis", "RI-certs-R"},
    "II": {"TKPG", "TA1", "SC1", "R", "RII-own"},                      # TA1 only through SC1
    "III": {"TKPG", "TA1", "SC1", "AH1", "CF1", "RIII-own"},            # TA1 only through SC1
}
TEX_TABLE = {   # the TeX's marks (bullet or 'via SC1' = used)
    "TKPG": {"I-X", "I-R", "II", "III"}, "TA1": {"I-X", "I-R", "II", "III"}, "SC1": {"I-R", "II", "III"},
    "STRUCT": {"I-X"}, "R": {"I-X", "I-R", "II"}, "T1": {"I-X", "I-R"}, "AH1": {"III"}, "CF1": {"III"},
    "RI-analysis": {"I-X", "I-R"}, "RII-own": {"II"}, "RIII-own": {"III"},
}
TEX_SURV = {"SC1": {"I-X"}, "STRUCT": {"I-R", "II", "III"}, "R": {"III"}, "T1": {"II", "III"},
            "AH1": {"I-X", "I-R", "II"}, "CF1": {"I-X", "I-R", "II"}, "RI-analysis": {"II", "III"},
            "RII-own": {"I-X", "I-R", "III"}, "RIII-own": {"I-X", "I-R", "II"}}
TEX_PAIRS = [{"SC1", "STRUCT"}, {"SC1", "R"}, {"SC1", "T1"}, {"SC1", "RI-analysis"}, {"SC1", "RI-certs-X"}]

res = {"table_agrees": True, "single": {}, "breaking_pairs": [], "missing_from_tex": []}
for dep, users in TEX_TABLE.items():
    mine = {r for r, S in ROUTES.items() if dep in S}
    if mine != users:
        res["table_agrees"] = False
        print("table mark differs for", dep, mine, users)
deps = sorted(set().union(*ROUTES.values()) - SHARED)
for dep in deps:
    surv = {r for r, S in ROUTES.items() if dep not in S}
    res["single"][dep] = sorted(surv)
    if dep in TEX_SURV and TEX_SURV[dep] != surv:
        print("survivor list differs for", dep, surv, TEX_SURV[dep])
        res["table_agrees"] = False
    assert surv, "a single non-shared failure breaks everything: " + dep
for a, b in itertools.combinations(deps, 2):
    if not any(a not in S and b not in S for S in ROUTES.values()):
        res["breaking_pairs"].append(sorted([a, b]))
        if {a, b} not in TEX_PAIRS:
            res["missing_from_tex"].append(sorted([a, b]))
print("single-failure survivors:", res["single"])
print("all breaking pairs:", res["breaking_pairs"])
print("breaking pairs missing from the TeX list:", res["missing_from_tex"])
json.dump(res, open("out/xc_robustness.json", "w"), indent=1)
print("XC-ROBUSTNESS DONE")
