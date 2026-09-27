#!/bin/zsh
# Auditor's TP replays: two sequential lanes (at most 2 compute processes).
P=/opt/homebrew/bin/python3
M=497689/1280000; A=8490713/25600000; B=1828193/5120000; C=2163319/6400000
( $P xa_tp.py si12_0102 $M $M 1 1   > out/xa_tp_si12_pp.log 2>&1 ;
  $P xa_tp.py si12_0102 $M $M 1 -1  > out/xa_tp_si12_pm.log 2>&1 ;
  $P xa_tp.py si12_0102 $M $M -1 1  > out/xa_tp_si12_mp.log 2>&1 ;
  $P xa_tp.py si20_0101 $A $B 1 1   > out/xa_tp_si20_0101_pp.log 2>&1 ;
  $P xa_tp.py si20_0101 $A $B -1 -1 > out/xa_tp_si20_0101_mm.log 2>&1 ) &
( $P xa_tp.py si20_0101 $C $C 1 -1  > out/xa_tp_si20_0101_pm.log 2>&1 ;
  $P xa_tp.py si20_0101 $C $C -1 1  > out/xa_tp_si20_0101_mp.log 2>&1 ;
  $P xa_tp.py si20_0202 $A $B 1 1   > out/xa_tp_si20_0202_pp.log 2>&1 ;
  $P xa_tp.py si20_0202 $A $B -1 -1 > out/xa_tp_si20_0202_mm.log 2>&1 ;
  $P xa_tp.py si20_0202 $C $C 1 -1  > out/xa_tp_si20_0202_pm.log 2>&1 ;
  $P xa_tp.py si20_0202 $C $C -1 1  > out/xa_tp_si20_0202_mp.log 2>&1 ) &
wait
echo ALL LANES DONE
