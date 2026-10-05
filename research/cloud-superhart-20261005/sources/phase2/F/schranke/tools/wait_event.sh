#!/bin/bash
# Wartet auf ein Ereignis, das einen Eingriff oder einen RESULT-Eintrag braucht (F/schranke, 04.10.2026, Übernahme).
# Endet und meldet, sobald (a) ein Wurzelschluss oder eine Baumübernahme in tmp/rr_lib/autocert.log steht, (b) eine Kettenrunde
# in tmp/rr_lib/summary.txt endet, (c) ein Baumtreiber auf dem Mac oder auf s17 nicht mehr läuft, (d) ein Baum-Log neu
# FEHLER meldet, oder (e) spätestens nach MAXWAIT Sekunden (Standard 7200, Lagebericht).  Nur lesend.
# usage: tools/wait_event.sh
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
cd $M || exit 1
TREES_MAC="ft_f9_c3:f9_c3_r.1 ft_f9_c3r2:f9_c3_r.2 ft_f9_c4:f9_c4_r.0"
TREES_S17="ft_f10_c3r1:f10_c3_r.1 ft_f10_c3r2:f10_c3_r.2"
n_close() { grep -c -E "Wurzelschluss eingetragen|übernommen" tmp/rr_lib/autocert.log 2>/dev/null; }
n_round() { wc -l < tmp/rr_lib/summary.txt | tr -d ' '; }
n_err() { cat $(for t in $TREES_MAC $TREES_S17; do echo ${t%%:*}/logs/tree_${t##*:}.log; done) 2>/dev/null | grep -c "FEHLER"; }
drivers_mac() { ps -Ao args | grep "[t]ree_driver.py" | grep -c "/ft_"; }
drivers_s17() { ssh -o BatchMode=yes -o ConnectTimeout=20 s17 "ps -Ao args | grep '[t]ree_driver.py' | grep -c /ft_" 2>/dev/null || echo "?"; }
c0=$(n_close); r0=$(n_round); e0=$(n_err); dm0=$(drivers_mac); ds0=$(drivers_s17)
t0=$(date +%s)
while true; do
  sleep 120
  c=$(n_close); r=$(n_round); e=$(n_err); dm=$(drivers_mac); ds=$(drivers_s17)
  [ "$c" != "$c0" ] && { echo "EREIGNIS Schluss/Übernahme:"; grep -E "Wurzelschluss eingetragen|übernommen" tmp/rr_lib/autocert.log | tail -$((c - c0)); exit 0; }
  [ "$r" != "$r0" ] && { echo "EREIGNIS Kettenrunde beendet:"; tail -$((r - r0)) tmp/rr_lib/summary.txt; exit 0; }
  [ "$e" != "$e0" ] && { echo "EREIGNIS neue FEHLER-Zeilen in Baum-Logs ($e0 -> $e)"; exit 0; }
  [ "$dm" != "$dm0" ] && { echo "EREIGNIS Baumtreiber Mac: $dm0 -> $dm"; exit 0; }
  [ "$ds" != "?" ] && [ "$ds0" != "?" ] && [ "$ds" != "$ds0" ] && { echo "EREIGNIS Baumtreiber s17: $ds0 -> $ds"; exit 0; }
  [ $(( $(date +%s) - t0 )) -ge ${MAXWAIT:-7200} ] && { echo "LAGEBERICHT nach $(( ($(date +%s) - t0) / 60 )) min ohne Ereignis"; exit 0; }
done
