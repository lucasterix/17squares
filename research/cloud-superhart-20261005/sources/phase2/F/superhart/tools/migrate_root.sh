#!/bin/bash
# Wurzelbaum von s17 nach s18 verschieben (vom Mac aus; F/schranke, 02.10.2026).  usage: tools/migrate_root.sh FAM RID
# Vorher in data/root_trees.json host=s18 setzen und auf beide Rechner verteilen (sonst startet der s17-Wächter den Treiber neu).
# 1. Treiber auf s17 beenden (eigene PID aus pids_trees.txt); 2. warten, bis kein Schritt des Baums mehr läuft;
# 3. Baumdatei, Zustände, Klassen- und Logdateien nach s18 kopieren; 4. auf s17 Baumdatei/Sperre/PID-Zeile entfernen;
# 5. Treiber auf s18 mit den Optionen aus data/root_trees.json starten (setzt bei den Zwischenständen fort).
fam=$1; rid=$2
S18="ssh -n -o BatchMode=yes -i $HOME/.ssh/s17_hetzner_ed25519 -o IdentitiesOnly=yes root@204.168.253.23"
pre="${fam}_${rid}"
ssh -n -o BatchMode=yes s17 "cd /root/schranke && pid=\$(grep \" $fam $rid\$\" pids_trees.txt | awk '{print \$1}' | tail -1); [ -n \"\$pid\" ] && ps -o args= -p \$pid | grep -q tree_driver && kill \$pid; echo \"s17 Treiber \$pid beendet\"" || exit 1
while true; do
  n=$(ssh -n -o BatchMode=yes s17 "ps -eo args | grep -v grep | grep -E 'tools/(rulecg|node_init|renorm|fresh_root)\.py' | grep -cE '${pre}[._]|--fam $fam --id ${rid//./\\.}(\\.| )'")
  [[ "$n" == 0 ]] && break
  echo "$(date '+%H:%M:%S') warte auf $n laufende Schritte von $fam $rid"; sleep 60
done
ssh -n -o BatchMode=yes s17 "cd /root/schranke && tar cf - \$(ls state/${pre}_*.pkl state/${pre}.*_*.pkl state/tree_${pre}.json state/cls_${pre}*.json logs/*_${pre}_* logs/*_${pre}.*_* certs/${pre}_* certs/${pre}.*_* 2>/dev/null)" | ssh -o BatchMode=yes -i $HOME/.ssh/s17_hetzner_ed25519 -o IdentitiesOnly=yes root@204.168.253.23 "cd /root/schranke && tar xf - && echo kopiert: \$(ls state/${pre}* | wc -l) Zustandsdateien" || exit 1
ssh -n -o BatchMode=yes s17 "cd /root/schranke && mkdir -p state/moved_s18 && mv state/tree_${pre}.json state/moved_s18/ && rm -f state/tree_${pre}.lock && grep -v \" $fam $rid\$\" pids_trees.txt > pids_tmp && mv pids_tmp pids_trees.txt && grep -v \"^$fam $rid\$\" tmp/rest16_s17.txt > t_tmp; mv t_tmp tmp/rest16_s17.txt"
# (02.10. 13:25) Treiber nicht in einer Hintergrund-Subshell starten: sonst steht deren PID in pids_trees.txt und ssh wartet
$S18 "cd /root/schranke && source env.sh; O=\$(\$PY -c \"import json;print(' '.join(json.load(open('data/root_trees.json'))['$fam $rid']['opts']))\"); nohup \$PY tools/tree_driver.py $fam $rid \$O < /dev/null > logs/treedrv_${pre}.out 2>&1 & echo \"\$! $fam $rid\" >> /root/schranke/pids_trees.txt; grep -q '^$fam $rid\$' /root/schranke/tmp/rest16_s18.txt || echo '$fam $rid' >> /root/schranke/tmp/rest16_s18.txt; echo gestartet auf s18"
echo "$(date '+%H:%M:%S') $fam $rid nach s18 verschoben"
