#!/bin/bash
# Server-Abschaltung (03.10.2026): alle eigenen Daten von s18 und s17 nach F/schranke/archive_servers/<Rechner>/ sichern
# (Zustände, Zertifikate, Logs, Proben, Band-zuerst-Verzeichnisse, Stopp-Protokolle).  Verlinkte Verzeichnisse (code, data,
# tools, kleddamag, burns, slots) in den bf*-Ordnern werden nicht verfolgt.
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke || exit 1
K="$HOME/.ssh/s17_hetzner_ed25519"
E18="ssh -o BatchMode=yes -o ConnectTimeout=20 -i $K -o IdentitiesOnly=yes"
for H in s18 s17; do
  if [ $H = s18 ]; then SRC=root@204.168.253.23:/root/schranke; RS="rsync -a -e \"$E18\""; else SRC=s17:/root/schranke; RS="rsync -a"; fi
  D=archive_servers/$H
  for p in state certs logs tmp bf bf_g20 bf2 bf3 bf4 data; do
    eval $RS --exclude "'*.lock'" --exclude "'*.tmp'" --no-links "$SRC/$p/" "$D/$p/" 2>/dev/null
  done
  eval $RS "'$SRC/stopped_*.txt'" "'$SRC/pids_trees*.txt'" "$D/" 2>/dev/null
  echo "$(date '+%H:%M:%S') $H fertig: $(du -sh $D | cut -f1)"
done
