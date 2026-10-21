"""xk_cover_tests.py -- non-vacuity tests of the auditor's cover test (xaudit-c14-orbit20-2).
(1) for every closed type, deleting the LAST box that is not redundant must break coverage: we delete each box in
    turn for the single types and report how many deletions break coverage (> 0 required);
(2) pair type (0101-,0101+) without the DS images, and with the boxes NOT re-oriented, and pp without the swapped
    copies -- informational: shows which ingredients the closure actually needs.
Usage: python3 xk_cover_tests.py"""
import gzip, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xk_cover as C

def boxes(name):
    return [json.loads(l)["box"] for l in gzip.open(C.find_file(name), "rt")]

ok = True
for name in ("S_0102_p", "S_010B_p", "S_010B_m", "S_0B0B_p"):
    B = boxes(name)
    assert C.covers(B, 1)[0]
    breaks = sum(1 for i in range(len(B)) if not C.covers(B[:i] + B[i + 1:], 1)[0])
    print(name, "boxes", len(B), "single deletions that break coverage:", breaks)
    ok = ok and breaks > 0
pm = [b[::-1] for j in ("H1H1_pm", "H1H1_pm_ta", "H1H1_pm_tb") for b in boxes(j)]          # oriented (m-, m+)
pmDS = [b[::-1] for j in ("H1H1_pm__DS", "H1H1_pm_ta__DS", "H1H1_pm_tb__DS") for b in boxes(j)]
print("(0101-,0101+): all 6 jobs:", C.covers(pm + pmDS, 2)[0], "| without DS images:", C.covers(pm, 2)[0],
      "| DS images only:", C.covers(pmDS, 2)[0], "| mixing orientations (DS not flipped):", C.covers(pm + [b[::-1] for b in pmDS], 2)[0])
pp = [b for j in ("H1H1_pp", "H1H1_pp_ta") for b in boxes(j)]
print("(0101+,0101+): with swapped copies:", C.covers(pp + [b[::-1] for b in pp], 2)[0], "| without:", C.covers(pp, 2)[0])
print("XK COVER TESTS", "PASS" if ok else "FAIL")
