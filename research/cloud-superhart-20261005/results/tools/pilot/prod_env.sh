# Produktionsumgebung des Cloud-Laufs (ab 05.10.2026 16:40 UTC): nur work/env.sh als Basis; Suchparameter bewusst aus den
# eingefrorenen Baumumgebungen (ft_*/env.sh, Stand 04./05.10.) übernommen, plus RR_ZERO_STOP/RR_ZERO_TOL (schranke RESULT.md
# 05.10. 07:27).  Nur Suche; Ausschlüsse gelten erst nach true_check und frischer exakter Python-/JS-Prüfung.
# usage: source prod_env.sh TREE     (TREE = ft_f9_c4 | ft_f10_c3r1 | ft_f10_c3r2)
source /home/user/17squares/research/cloud-superhart-20261005/work/env.sh
export TB_WIDTHS=1/1500 THM_LIBS=0
export EARLY_OPEN=0.02 EARLY_OPEN_IT=10 BF_MINGAP=0.012
export NODE_POOL=1 RR_POOL=1 PURGE_MIN=3000
export ROUND_FLAT=1e-3 ROUND_FLAT_IT=5 ROUND_FLAT_MARGIN=0.002 CHECK_BELOW=0.0005
unset SHADOW_LIB SHADOW_KIND
export RR_IMPORT=$CLOUD_RUNTIME/phase2/F/schranke/tmp/lib/all_active.pkl
export PR_NPTS_KEEP=3000 PR_NRULES_KEEP=2000
export SPLIT_PROBE=1 SPLIT_PROBE_MIN=0.002 SPLIT_PROBE_NCUT=1 SPLIT_PROBE_TLIM=1200
export RR_COMPACT=1 RR_POOL_SHRINK=1 RR_REFRESH_IT=8
export EARLY_MARGIN=0.003 EARLY_MARGIN_IT=10
export PURGE_SLACK=1e-4 PURGE_AGE=6 RR_ROW_SLACK=0.05 RR_POOL_PASSES=1 RR_COMPACT_RC=0.05 RR_REFRESH_MAXADD=3000 RR_DROP_RC=0.05 RR_COMPACT_MAX=3000 RR_LP_MAXCOLS=3000
export TREE_ROUND_TBUDGET=40000
export RR_ZERO_STOP=6 RR_ZERO_TOL=5e-5
export NICE=5
case "$1" in
  ft_f10_c3r1|ft_f10_c3r2) export STALL_GAIN=0.006;;   # f10_c3-Bäume: wie ft_f10_c3r*/env.sh (04.10. 23:50)
  ft_f9_c4) unset STALL_GAIN;;
  *) echo "unknown tree $1"; return 2;;
esac
cloud_use_tree "$1"
