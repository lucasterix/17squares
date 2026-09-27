from pathlib import Path
from math import comb,factorial
import json,hashlib
P=Path(__file__).resolve().parent
coeff=[1,2,4,8,16,16];dp=[1]+[0]*17
for e in range(84):
 nxt=[0]*18
 for k in range(18):
  for j,c in enumerate(coeff):
   if k+j<=17:nxt[k+j]+=dp[k]*c
 dp=nxt
word=sum(dp)
planar=44*85*16**84*2**43
bound=planar*word*factorial(17)
loose_multigraph=44*85*comb(990+84-1,84)*2**43*word*factorial(17)
d={'kind':'rigorous finite combinatorial overcount, NOT measured type count or CPU prediction','new_core_vertex_cap':44,'new_core_edge_cap':84,'integer_constraints_saturator_not_geometric_witness':{'s':17,'b':17,'q2':0,'q3':20,'q4':6,'m':52},'sum_word_assignments_at_most_17_bodies_84_edges':str(word),'naive_47_power84':str(47**84),'word_coefficients_by_total_bodies':list(map(str,dp)),'rooted_plane_encoding_type_bound':str(planar),'decorated_labeled_core_bound':str(bound),'decorated_labeled_core_decimal_digits':len(str(bound)),'fallback_nonplanar_multigraph_bound':str(loose_multigraph),'fallback_decimal_digits':len(str(loose_multigraph)),'full_feature_overcount_decimal_digits':len(str(bound*8**104*9**52*2497**52)),'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
(P/'ENUMERATION_BOUNDS.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps({k:v for k,v in d.items() if k not in ['word_coefficients_by_total_bodies','naive_47_power84','fallback_nonplanar_multigraph_bound','decorated_labeled_core_bound','rooted_plane_encoding_type_bound']}))
