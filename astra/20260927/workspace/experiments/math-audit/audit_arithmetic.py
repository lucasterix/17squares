import json, hashlib
from pathlib import Path
from fractions import Fraction as F
import sympy as s
ROOT=Path("/Users/lucas/Documents/ChatGPT/maths")
OUT=Path(__file__).parent
J=json.loads((ROOT/"17squares-solo/phase1/shared/e1_exact.json").read_text())
x=s.symbols("x")
Pt=s.Poly.from_list(J["P_t_desc"],x,domain=s.QQ)
PL=s.Poly.from_list(J["P_L_desc"],x,domain=s.QQ)
num=(x+1)*(x+5); den=1+2*x-x*x
relation=s.Poly(sum(s.Rational(a)*num**(18-i)*den**i for i,a in enumerate(J["P_L_desc"])),x).rem(Pt)
R={"Pt_degree":Pt.degree(),"Pt_irreducible":bool(Pt.is_irreducible),"Pt_total_real_roots":int(Pt.count_roots(-s.oo,s.oo)),"Pt_roots_in_3over8_1over2":int(Pt.count_roots(s.Rational(3,8),s.Rational(1,2))),"PL_irreducible":bool(PL.is_irreducible),"PL_roots_46755_10000_46756_10000":int(PL.count_roots(s.Rational(46755,10000),s.Rational(46756,10000))),"PL_substitution_remainder_zero":relation.is_zero}
assert R["Pt_irreducible"] and R["PL_irreducible"] and R["PL_substitution_remainder_zero"]
def rows(p):
    return [d for l in p.read_text().splitlines() if "idx" in (d:=json.loads(l)) and "min" in d]
a=rows(ROOT/"17squares-solo/phase2/S8/s8-kleddamag/out/pathA_full_T464002.jsonl")
assert len(a)==2048 and sorted(d["idx"] for d in a)==list(range(2048))
assert all(d["match_min"] and d["match_cells"] for d in a)
g=min(d["min"] for d in a); M=16978369232
s8=json.loads((ROOT/"17squares-solo/phase2/S8/s8-kleddamag/data/certificate.json").read_text())
assert F(s8["L"])/F(s8["A"])==F(232001,50000)
R["S8_stored_full_ledger"]={"distinct_complete":True,"Gamma":g,"M":M,"surplus":17*g-M,"all_receipt_matches":True}
prefix=ROOT/"17squares-solo/phase2/G/g2-sixtilt-charge"
a=rows(prefix/"out/verA_fourtilt_5deg_V.jsonl"); b=rows(prefix/"out/verB_fourtilt_5deg_V.jsonl")
assert len(a)==len(b)==2048
A={d["idx"]:d["min"] for d in a}; B={d["idx"]:d["min"] for d in b}
assert len(A)==2048 and A==B and set(A)==set(range(2048))
cert=json.loads((prefix/"certs/fourtilt_5deg_V.json").read_text())
# alpha/2 bound sin(y)<=y, cos(y)>=1-y^2/2 ensures coverage conservatively
assert F(cert["L"])/F(cert["A"])==F(11689,2500)
alpha=F(8727,100000); y=alpha/2; ua=y/(1-y*y/2)
conditioned=[i for i,e in enumerate(cert["entries"]) if F(e[0])<=ua]
Gs=min(A[i] for i in conditioned); Ga=min(A.values()); MM=cert["budget_units"]
assert 14*Gs+3*Ga>MM
R["FOUR_TILT_stored_ledger"]={"distinct_complete_both_paths":True,"both_paths_agree":True,"conditioned_intervals":len(conditioned),"Gs":Gs,"Ga":Ga,"M":MM,"surplus":14*Gs+3*Ga-MM,"angle_radian":str(alpha),"conservative_half_angle":str(ua)}
R["gaps"]={"to_master_46198":str(s.N(4.675530093604551-s.Rational(23099,5000),16)),"to_S8_464002":str(s.N(4.675530093604551-s.Rational(232001,50000),16)),"to_new_pending_466001":str(s.N(4.675530093604551-s.Rational(466001,100000),16))}
(OUT/"audit_arithmetic.json").write_text(json.dumps(R,indent=2)+"\n")
print(json.dumps(R,indent=2))
