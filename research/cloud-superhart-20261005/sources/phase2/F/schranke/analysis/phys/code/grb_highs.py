"""Minimaler Ersatz für highspy.Highs auf Basis von gurobipy (nur die Aufrufe, die capped_lp/interval_class_lp/
tied_lp nutzen).  Aktivieren:  import grb_highs; grb_highs.install()   (vor dem Import von tbnb).
Umgebung: GRB_METHOD (-1 auto, 0 primal, 1 dual, 2 barrier), GRB_THREADS (Standard 1), GRB_CROSSOVER (Standard -1)."""
import os, math
import numpy as np
import gurobipy as gp
from gurobipy import GRB
import highspy

_ENV = None
def _env():
    global _ENV
    if _ENV is None:
        _ENV = gp.Env(empty=True); _ENV.setParam('OutputFlag', 0); _ENV.start()
    return _ENV

INF = highspy.kHighsInf
MS = highspy.HighsModelStatus
_STAT = {GRB.OPTIMAL: MS.kOptimal, GRB.TIME_LIMIT: MS.kTimeLimit, GRB.UNBOUNDED: MS.kUnbounded,
         GRB.INFEASIBLE: MS.kInfeasible, GRB.INF_OR_UNBD: MS.kUnboundedOrInfeasible}
_NAME = {MS.kOptimal: 'Optimal', MS.kTimeLimit: 'Time limit reached', MS.kUnbounded: 'Unbounded',
         MS.kInfeasible: 'Infeasible', MS.kUnboundedOrInfeasible: 'Primal infeasible or unbounded'}

BIG = float(os.environ.get('GRB_FREE_BOUND', '1e4'))
def _b(v, free=False):
    # freie Variablen (Klassenwerte G) werden auf +-BIG begrenzt: HiGHS liefert bei unbeschränktem ersten LP
    # (Klasse ohne Zeile, vgl. Nachtrag 7) trotzdem einen Punkt, Gurobi nicht; mit der Schranke ist das LP lösbar
    # und die Schnittebenen-Schleife ergänzt die fehlenden Zeilen.  Beschränkte Optima (|G| << BIG) bleiben gleich.
    if v >= INF: return BIG if free else GRB.INFINITY
    if v <= -INF: return -BIG if free else -GRB.INFINITY
    return float(v)

class _Obj: pass

class GrbHighs:
    def __init__(self):
        self.m = gp.Model(env=_env()); self.v = []; self.c = []; self.sense = []
        self.m.setParam('Threads', int(os.environ.get('GRB_THREADS', '1')))
        self.m.setParam('Method', int(os.environ.get('GRB_METHOD', '-1')))
        self.m.setParam('Crossover', int(os.environ.get('GRB_CROSSOVER', '-1')))
        self.m.setParam('NumericFocus', int(os.environ.get('GRB_NUMFOCUS', '0')))
        self._st = MS.kNotset
    def setOptionValue(self, k, v):
        if k == 'time_limit': self.m.setParam('TimeLimit', float(v))
        return highspy.HighsStatus.kOk            # Löserwahl kommt aus GRB_METHOD
    def addVars(self, n, lo, hi):
        for a, b in zip(lo, hi): self.v.append(self.m.addVar(lb=_b(a, True), ub=_b(b, True)))
    def changeColsCost(self, n, idx, cost):
        for i, c in zip(idx, cost): self.v[int(i)].Obj = float(c)
    def changeColsBounds(self, n, idx, lo, hi):
        for i, a, b in zip(idx, lo, hi): self.v[int(i)].LB = _b(a); self.v[int(i)].UB = _b(b)
    def addRow(self, lo, hi, nnz, idx, val):
        e = gp.LinExpr([float(x) for x in val], [self.v[int(i)] for i in idx])
        if lo <= -INF: c = self.m.addLConstr(e, GRB.LESS_EQUAL, float(hi)); s = '<'
        elif hi >= INF: c = self.m.addLConstr(e, GRB.GREATER_EQUAL, float(lo)); s = '>'
        else: raise NotImplementedError('Bereichszeile')
        self.c.append(c); self.sense.append(s)
    def changeRowBounds(self, i, lo, hi):
        self.c[i].RHS = float(hi) if self.sense[i] == '<' else float(lo)
    def changeRowsBounds(self, n, idx, lo, hi):
        for i, a, b in zip(idx, lo, hi): self.changeRowBounds(int(i), a, b)
    def deleteRows(self, n, idx):
        s = set(int(i) for i in idx)
        self.m.remove([self.c[i] for i in s])
        self.c = [c for i, c in enumerate(self.c) if i not in s]; self.sense = [x for i, x in enumerate(self.sense) if i not in s]
    def run(self):
        self.m.optimize()
        self._st = _STAT.get(self.m.Status, MS.kUnknown)
        return highspy.HighsStatus.kOk
    def getModelStatus(self): return self._st
    def modelStatusToString(self, st): return _NAME.get(st, 'Unknown')
    def getSolution(self):
        o = _Obj()
        if self.m.SolCount > 0:
            o.col_value = self.m.getAttr('X', self.v)
            try: o.row_dual = self.m.getAttr('Pi', self.c)
            except gp.GurobiError: o.row_dual = [0.0] * len(self.c)
            rhs = self.m.getAttr('RHS', self.c); sl = self.m.getAttr('Slack', self.c)
            o.row_value = [r - s for r, s in zip(rhs, sl)]
        else:
            o.col_value = [0.0] * len(self.v); o.row_dual = [0.0] * len(self.c); o.row_value = [0.0] * len(self.c)
        return o
    def getInfo(self):
        o = _Obj(); o.objective_function_value = self.m.ObjVal if self.m.SolCount > 0 else 1e30; return o

def install():
    highspy.Highs = GrbHighs
