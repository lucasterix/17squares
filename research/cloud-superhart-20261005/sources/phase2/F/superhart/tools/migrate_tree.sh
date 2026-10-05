#!/bin/bash
# Einen Regel-CG-Baum von s17 nach s18 verschieben (vom Mac aus).  usage: tools/migrate_tree.sh FAM RID [PAR]
# 1. Treiber auf s17 beenden (eigene PID aus pids_trees.txt); 2. warten, bis kein Schritt des Baums mehr läuft;
# 3. Baumdatei, Zustände, Klassen- und Logdateien nach s18 kopieren; 4. auf s17 Baumdatei/Sperre/PID-Zeile entfernen;
# 5. Treiber auf s18 starten (setzt bei den Zwischenständen fort).
fam=$1; rid=$2; par=${3:-6}
K="$HOME/.ssh/s17_hetzner_ed25519"; S18="ssh -o BatchMode=yes -i $K -o IdentitiesOnly=yes root@204.168.253.23"
pre="${fam}_${rid}"
ssh -o BatchMode=yes s17 "cd /root/schranke && pid=\$(grep \" $fam $rid\$\" pids_trees.txt | awk '{print \$1}' | tail -1); [ -n \"\$pid\" ] && kill \$pid; echo \"Treiber \$pid beendet\"" || exit 1
while true; do
  n=$(ssh -o BatchMode=yes s17 "ps -eo args | grep -v grep | grep -E 'tools/(rulecg|node_init|renorm|fresh_root)\.py' | grep -cE '${pre}[._]|--fam $fam --id ${rid//./\\.}(\\.| )'")
  [[ "$n" == 0 ]] && break
  echo "$(date '+%H:%M:%S') warte auf $n laufende Schritte von $fam $rid"; sleep 60
done
ssh -o BatchMode=yes s17 "cd /root/schranke && tar cf - \$(ls state/${pre}_*.pkl state/${pre}.*_*.pkl state/tree_${pre}.json state/cls_${pre}*.json logs/*_${pre}_* logs/*_${pre}.*_* 2>/dev/null)" | $S18 "cd /root/schranke && tar xf - && echo kopiert: \$(ls state/${pre}* | wc -l) Zustandsdateien" || exit 1
ssh -o BatchMode=yes s17 "cd /root/schranke && rm -f state/tree_${pre}.json state/tree_${pre}.lock && grep -v \" $fam $rid\$\" pids_trees.txt > pids_tmp && mv pids_tmp pids_trees.txt && grep -v \"^$fam $rid\$\" tmp/trees_s17_aktiv.txt > t_tmp; mv t_tmp tmp/trees_s17_aktiv.txt"
$S18 "cd /root/schranke && source env.sh && nohup \$PY tools/tree_driver.py $fam $rid --slots 26 --par $par --rss_gb 8 > logs/treedrv_${pre}.out 2>&1 & echo \"\$! $fam $rid\" >> /root/schranke/pids_trees.txt; echo '$fam $rid' >> /root/schranke/tmp/trees_s18.txt; echo gestartet auf s18"
rm -f state/tree_${pre}.json   # Mac: alte Kopie verwerfen, kommt beim nächsten Abgleich von s18
