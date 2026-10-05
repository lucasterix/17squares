"""NUMERISCHE primäre Bild-LP und sekundäre Wahl kleiner Ladungskosten.

Der primäre Dualzeuge bleibt getrennt von der sekundären Gewichtswahl.
Eine reservierte Zeile wird vor allen Platzierungszeilen eingefügt.
"""
import numpy as np
import highspy
from physical_frame_lp import PhysicalLP

class CostPhysicalLP(PhysicalLP):
    def __init__(self,*args,lex_tolerance=1e-4,**kwargs):
        super().__init__(*args,**kwargs);self.primary_cost=np.array(self.h.getLp().col_cost_);self.cost_cost=np.r_[self.S.cost,np.zeros(self.C)];self.lex_tolerance=lex_tolerance;self.lex_enabled=False
        nz=np.flatnonzero(self.primary_cost).astype(np.int32);self.h.addRow(-highspy.kHighsInf,highspy.kHighsInf,len(nz),nz,self.primary_cost[nz]);self.off=2;self.primary_binding=False;self.primary_cap_dual=0.;self.primary_bound_dual=0.
    def solve(self):
        ids=np.arange(self.K+self.C,dtype=np.int32);self.h.changeRowBounds(1,-highspy.kHighsInf,highspy.kHighsInf);self.h.changeColsCost(len(ids),ids,self.primary_cost);self._dirty=True
        M=super().solve();sol=self.h.getSolution();mu=np.abs(np.array(sol.row_dual))[2:];rowval=np.array(sol.row_value)[2:];self.primary_cap_dual=abs(float(sol.row_dual[0]));at=np.flatnonzero(self.w>=self.wmax*(1-1e-3));self.primary_bound_dual=float(np.abs(np.array(sol.col_dual)[at]).max()) if len(at) else 0.;self.primary_binding=self.primary_cap_dual>1e-9 or self.primary_bound_dual>1e-9
        if self.lex_enabled and self.status=='Optimal':
            self.h.changeRowBounds(1,-highspy.kHighsInf,M+self.lex_tolerance);self.h.changeColsCost(len(ids),ids,self.cost_cost);self._dirty=True;super().solve();assert self.status=='Optimal'
            actual=float(self.primary_cost@np.r_[self.w,self.G]);assert actual<=M+self.lex_tolerance+1e-5
            self.h.changeRowBounds(1,-highspy.kHighsInf,highspy.kHighsInf);self.h.changeColsCost(len(ids),ids,self.primary_cost);self._dirty=True
        self.mu=mu;self.rowval=rowval;self._last_obj=M;return M
    def binding(self):return self.primary_binding
