#!/usr/bin/env python3
"""static_str_sites.py -- resolve/adversary-admit-f0 (finding R-A).

Lists, with the standard-library ast module, every place in a checker source where an
integer (or a Fraction, whose str() formats two integers) can be converted to or from a
decimal string: str(...), repr(...), int(<str>), format(...), '%'-formatting, f-strings,
json.dumps / json.loads.  Each site is printed with its line number and enclosing function,
so that the case analysis in REPORT.txt ("which conversions happen after parsing, and can
any of them reach a decision?") can be re-checked line by line.  This is an inventory
helper, not a proof: the proof is the written case analysis over the listed lines.

Replay:  /opt/homebrew/bin/python3 static_str_sites.py object_8cff644/admit_indep.py
"""
import ast
import sys


def enclosing(tree):
    owner = {}
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.ClassDef)):
            for node in ast.walk(fn):
                owner.setdefault(id(node), fn.name)
    return owner


def main(path):
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src)
    owner = {}
    # innermost enclosing function: walk functions in source order, later (inner) ones overwrite
    funcs = sorted((n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.ClassDef))),
                   key=lambda n: (n.lineno, -n.end_lineno))
    for fn in funcs:
        for node in ast.walk(fn):
            owner[id(node)] = fn.name
    sites = []
    for node in ast.walk(tree):
        kind = None
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name) and f.id in ("str", "repr", "int", "format"):
                kind = f.id + "()"
            elif isinstance(f, ast.Attribute) and f.attr in ("dumps", "loads", "format"):
                kind = "." + f.attr + "()"
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod) and \
                isinstance(node.left, ast.Constant) and isinstance(node.left.value, str):
            kind = "'%'-format"
        elif isinstance(node, ast.JoinedStr):
            kind = "f-string"
        if kind:
            seg = ast.get_source_segment(src, node) or ""
            seg = " ".join(seg.split())
            sites.append((node.lineno, kind, owner.get(id(node), "<module>"), seg[:90]))
    sites.sort()
    for ln, kind, fn, seg in sites:
        print("%4d  %-12s %-22s %s" % (ln, kind, fn, seg))
    print("total sites:", len(sites))


if __name__ == "__main__":
    main(sys.argv[1])
