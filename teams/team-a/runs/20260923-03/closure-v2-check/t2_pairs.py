#!/usr/bin/env python3
"""closure-v2-check T2: from the dependency table of Sec. robust (marks copied from v1 = v2, table unchanged),
enumerate the non-shared single failures that leave <= 1 route and all unordered pairs of non-shared failures
that break every route. Mark 'via SC1' counts as use only through SC1 and is ignored for non-shared items."""
from itertools import combinations
ROUTES = {'I-X', 'I-R', 'II', 'III'}
USE = {  # non-shared dependencies -> routes that use them (directly)
    'SC1': {'I-R', 'II', 'III'}, 'STRUCT': {'I-X'}, 'R': {'I-X', 'I-R', 'II'}, 'T1': {'I-X', 'I-R'},
    'AH1': {'III'}, 'CF1': {'III'}, 'RouteI-analysis': {'I-X', 'I-R'}, 'certs-X': {'I-X'}, 'certs-R': {'I-R'},
    'RouteII-own': {'II'}, 'RouteIII-own': {'III'}}
single = {k: sorted(ROUTES - v) for k, v in USE.items()}
print('survivors per single failure:', single)
assert all(single[k] for k in USE), 'some single non-shared failure breaks every route'
pairs = sorted(tuple(sorted(p)) for p in combinations(USE, 2) if USE[p[0]] | USE[p[1]] == ROUTES)
print(len(pairs), 'breaking pairs:', pairs)
V2 = {('SC1', 'STRUCT'), ('R', 'SC1'), ('SC1', 'T1'), ('RouteI-analysis', 'SC1'), ('SC1', 'certs-X'),
      ('AH1', 'R'), ('CF1', 'R'), ('R', 'RouteIII-own')}
print('T2 EIGHT PAIRS MATCH' if set(pairs) == V2 else 'T2 MISMATCH')
