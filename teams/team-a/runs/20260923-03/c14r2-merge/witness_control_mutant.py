"""witness_control_mutant.py -- negative test of witness_control.py: pretend that one INCOMPLETE job whose
cells/signs are those of a witness restriction is complete (kernel A verdict flipped), and require that
witness_control.py then reports a violation.  Also flips one single's F-domain to empty.  Expect: MUTANT DETECTED x2."""
import io
import contextlib
import witness_control as W

orig = W.verdicts_A


def run(patch):
    def fake(jobs):
        a, m, f = orig(jobs)
        a = dict(a)
        patch(a, jobs)
        return a, m, f
    W.verdicts_A = fake
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        W.main()
    W.verdicts_A = orig
    return buf.getvalue()


def flip_pair(a, jobs):
    a["mpairs_155_1e220e11-1e220e11_pp"] = True


out = run(flip_pair)
print("mutant 1 (pair job flipped to complete):", "MUTANT DETECTED" if "WITNESS CONTROL FAIL" in out else "NOT DETECTED")
orig_jl = W.jl


def fake_jl(p):
    d = orig_jl(p)
    if p.endswith("msingles.jsonl"):
        for j, r in d.items():
            if r.get("si") == 120 and r.get("region") == [0, "e00", 0, "e00"] and r.get("sign") == 1:
                r["open"] = []
    return d


W.jl = fake_jl
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    W.main()
W.jl = orig_jl
print("mutant 2 (one single's F-domain emptied):", "MUTANT DETECTED" if "WITNESS CONTROL FAIL" in buf.getvalue() else "NOT DETECTED")
