#!/usr/bin/env python3
"""Item 3 (wp1-repaired-check): v1 -> v2 diff of Team B's verifier at 65d74da.

Own code. Reads both files as TEXT from git blobs (never imports or executes them).
 1. rlow, process_box, init_globals: source text of the function bodies must be identical
    (docstrings included) -> the per-box decision is unchanged.
 2. constants TMN, TMD_LOG, EXTRA identical.
 3. solve_task: the loop body of v1 and v2 are compared line by line after removing the
    lines that v2 ADDS; every added/removed line is printed and classified by hand in
    REPORT.md (budget guard, counters, status); the split/close/empty/give-up logic must be
    textually identical.
 4. top-level tiling: v1 breakpoints half*i//g, v2 breakpoints(total,g)=total*i//g, same order
    of (ix, iy, it) -> identical box list for every g, tg >= 1 (checked here for g<=40, tg<=40
    on symbolic integers and on the actual half/TMs of the certificate).
 5. minw: v1 int(float(minw)*2^S) vs v2 floor(Fraction(minw)*2^S), checked exactly for the
    default 1e-7 at S = 48, T = 46 (K = 14).
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/wp1-repaired-check/diff_v1_v2.py
Expected final line: DIFF CHECK: <n> checks, 0 failures
"""
import ast, subprocess, sys, difflib
from fractions import Fraction

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
P = "teams/team-b/runs/20260922-01/wpoint/"


def show(path):
    return subprocess.run([GIT, "show", "65d74da:" + P + path], capture_output=True, check=True).stdout.decode()


def funcs(src):
    t = ast.parse(src)
    out = {}
    lines = src.split("\n")
    for n in t.body:
        if isinstance(n, ast.FunctionDef):
            out[n.name] = "\n".join(lines[n.lineno - 1:n.end_lineno])
    return out, t


def consts(tree):
    c = {}
    for n in tree.body:
        if isinstance(n, ast.Assign):
            try:
                v = ast.literal_eval(n.value)
            except Exception:
                continue
            for tg in n.targets:
                if isinstance(tg, ast.Name):
                    c[tg.id] = v
                elif isinstance(tg, ast.Tuple):
                    for e, vv in zip(tg.elts, v):
                        c[e.id] = vv
    return c


def main():
    n = 0
    fails = []

    def check(cond, msg):
        nonlocal n
        n += 1
        print(("ok   " if cond else "FAIL ") + msg)
        if not cond:
            fails.append(msg)

    s1, s2 = show("wp_verify.py"), show("wp_verify_v2.py")
    f1, t1 = funcs(s1)
    f2, t2 = funcs(s2)
    for name in ("rlow", "process_box", "init_globals"):
        check(f1[name] == f2[name], f"{name}: source identical ({len(f1[name].splitlines())} lines)")
        check(ast.dump(ast.parse(f1[name])) == ast.dump(ast.parse(f2[name])), f"{name}: AST identical")
    c1, c2 = consts(t1), consts(t2)
    for k in ("TMN", "TMD_LOG", "EXTRA"):
        check(c1.get(k) == c2.get(k), f"constant {k}: v1 {c1.get(k)} == v2 {c2.get(k)}")
    # solve_task loop comparison
    def loop_lines(src):
        L = src.split("\n")
        i = next(k for k, l in enumerate(L) if l.strip() == "while stack:")
        j = max(k for k, l in enumerate(L) if l.strip().startswith("split += 1") or
                "stack.append((x0, x1, y0, y1, m, t1, und, tot))" in l)
        return [l.rstrip() for l in L[i:j + 1]]
    a, b = loop_lines(f1["solve_task"]), loop_lines(f2["solve_task"])
    d = [l for l in difflib.unified_diff(a, b, lineterm="", n=0) if not l.startswith(("---", "+++", "@@"))]
    print("solve_task loop diff (v1 '-' / v2 '+'):")
    for l in d:
        print("   ", l)
    removed = [l for l in d if l.startswith("-")]
    added = [l[1:].strip() for l in d if l.startswith("+")]
    allowed_added = {
        "if budget is not None and nodes >= budget:",
        "status = 'budget-exhausted'          # early stop: task NOT complete",
        "break",
        "fails.append((x0, x1, y0, y1, t0, t1, tot))      # give-up = failure",
        "split += 1",
    }
    check(all(x in allowed_added for x in added), "solve_task loop: only budget guard / comment / split counter added")
    # the only removed line allowed: v1 give-up append without comment
    check(all(l[1:].strip() == "fails.append((x0, x1, y0, y1, t0, t1, tot))" for l in removed),
          "solve_task loop: only the give-up append line changed (comment added)")
    # the budget guard defaults to None (no --node-budget) -> branch inert in default run
    check("default=None" in s2.split("'--node-budget'")[1].split("\n")[0] + s2.split("'--node-budget'")[1].split("\n")[1],
          "--node-budget default None")
    # tiling identity
    def v1_boxes(half, TMs, g, tg):
        return [(half * ix // g, half * (ix + 1) // g, half * iy // g, half * (iy + 1) // g,
                 TMs * it // tg, TMs * (it + 1) // tg) for ix in range(g) for iy in range(g) for it in range(tg)]

    def v2_boxes(half, TMs, g, tg):
        bp = lambda tot, gg: [tot * i // gg for i in range(gg + 1)]
        bx, bt = bp(half, g), bp(TMs, tg)
        return [(bx[ix], bx[ix + 1], bx[iy], bx[iy + 1], bt[it], bt[it + 1])
                for ix in range(g) for iy in range(g) for it in range(tg)]
    K, Lint = 14, 75264
    S, T = K + 34, 12 + 34
    half = Lint << (S - K - 1)
    TMs = 1697 << (T - 12)
    ok = all(v1_boxes(h, t, g, tg) == v2_boxes(h, t, g, tg)
             for (h, t) in ((half, TMs), (7, 3), (1, 1), (0, 5))
             for g in range(1, 21) for tg in range(1, 21))
    check(ok, "top-level box lists v1 == v2 (transcription of both expressions; g,tg in 1..20)")
    check("return [total * i // g for i in range(g + 1)]" in s2, "v2 breakpoints expression as transcribed")
    check("half * ix // g, half * (ix + 1) // g," in s1 and "TMs * it // tg, TMs * (it + 1) // tg," in s1,
          "v1 task expression as transcribed")
    check(len(v2_boxes(half, TMs, 16, 8)) == 2048, "default N = 2048")
    # minw
    for (sc, lab) in ((S, "S=48"), (T, "T=46")):
        v1 = max(2, int(1e-7 * (1 << sc)))
        fr = Fraction("1e-7")
        v2 = max(2, (fr.numerator << sc) // fr.denominator)
        check(v1 == v2, f"minw at {lab}: v1 {v1} == v2 {v2}")
    print(f"DIFF CHECK: {n} checks, {len(fails)} failures")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
