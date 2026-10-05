#!/bin/bash
# Wurzelketten auf s17 zurückholen (F/schranke, 05.10.2026, 03:30; Übernahme).  Die Kettenvariante D (tmp/rr_lib/run_v.sh,
# TAGSUF=D) läuft auf s17 (61 GB Speicher; der Mac lagert bei 16 GB aus).  Alle 5 min: s17:tmp/rr_lib/summary.txt nach
# tmp/rr_lib/summary_s17.txt holen, Zustände und Logs der Variante (Muster *D.pkl, *D.log) zurückkopieren, neue Zeilen an
# tmp/rr_lib/summary.txt anhängen.  Eine Ausschluss-Zeile erst, wenn ihr Zustand auf dem Mac liegt; tmp/rr_lib/autocert.sh
# prüft ihn dann unverändert auf dem Mac (cert_root.sh, root_close.sh).  Stopp über tmp/rr_lib/STOP_RRPULL.
# usage: tools/rr_pull_s17.sh [SUFFIX]
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
SUF=${1:-D}
cd $M || exit 1
seen=$M/tmp/rr_lib/summary_s17_seen.txt; touch $seen
while [ ! -f $M/tmp/rr_lib/STOP_RRPULL ]; do
  rsync -a -e 'ssh -o BatchMode=yes -o ConnectTimeout=20' s17:$M/tmp/rr_lib/summary.txt $M/tmp/rr_lib/summary_s17.txt 2>/dev/null
  rsync -a -e 'ssh -o BatchMode=yes -o ConnectTimeout=20' --include="round_*${SUF}.log" --include="*_PR*${SUF}.pkl" --exclude='*' \
    s17:$M/tmp/rr_lib/ $M/tmp/rr_lib/ 2>/dev/null
  if [ -f $M/tmp/rr_lib/summary_s17.txt ]; then
    while IFS= read -r line; do
      [ -z "$line" ] && continue
      grep -qxF -- "$line" $seen && continue
      set -- $line
      case "$4" in *${SUF}) ;; *) continue;; esac
      case "$line" in *" excluded "*) [ -f $M/tmp/rr_lib/${2}_${3}_${4}.pkl ] || continue;; esac
      echo "$line" >> $M/tmp/rr_lib/summary.txt; echo "$line" >> $seen
    done < $M/tmp/rr_lib/summary_s17.txt
  fi
  sleep 300
done
