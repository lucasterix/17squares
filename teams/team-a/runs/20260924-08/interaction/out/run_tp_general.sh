#!/bin/zsh
# two lanes, sequential within a lane (at most 2 compute processes)
P=/opt/homebrew/bin/python3
A=8490713/25600000; B=1828193/5120000; C=2163319/6400000
( $P tp_general.py si12_0102 497689/1280000 497689/1280000 -1 -1 > out/tpg_si12_mm.log 2>&1 ;
  $P tp_general.py si20_0101 $A $B 1 1 > out/tpg_si20_0101_pp.log 2>&1 ;
  $P tp_general.py si20_0101 $A $B -1 -1 > out/tpg_si20_0101_mm.log 2>&1 ;
  $P tp_general.py si20_0101 $C $C 1 -1 > out/tpg_si20_0101_pm.log 2>&1 ) &
( $P tp_general.py si20_0202 $A $B 1 1 > out/tpg_si20_0202_pp.log 2>&1 ;
  $P tp_general.py si20_0202 $A $B -1 -1 > out/tpg_si20_0202_mm.log 2>&1 ;
  $P tp_general.py si20_0202 $C $C 1 -1 > out/tpg_si20_0202_pm.log 2>&1 ) &
wait
