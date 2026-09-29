#!/bin/zsh
# Holt stündlich die JS-Ausgaben (leaf_*_js_out.json) vom Server und pusht sie auf local-results
# (steps/js_offload/README.md: js_results/cloud/<familie>/, js_results/local-results/<familie>/).
setopt null_glob
cd ~/s17/17squares/research/claude-global-20260928/steps/local
G=/Library/Developer/CommandLineTools/usr/bin/git
collect() {
  for kind in cloud local; do
    dst=js_results/$([ $kind = cloud ] && echo cloud || echo local-results)
    mkdir -p $dst
    rsync -a --include='*/' --include='cert/leaf_*_js_out.json' --exclude='*' s17:/root/s17/jsx/work/$kind/ $dst/.tmp_$kind/ 2>/dev/null
    for fam in $dst/.tmp_$kind/tbnb_*; do
      f=${fam:t}; mkdir -p $dst/$f
      cp $fam/cert/leaf_*_js_out.json $dst/$f/ 2>/dev/null
    done
    rm -rf $dst/.tmp_$kind
  done
  scp -q s17:/root/s17/jsx/js_run.log js_results/js_run.log 2>/dev/null
  $G add js_results JS_OFFLOAD_STATUS.md 2>/dev/null
  if ! $G diff --cached --quiet; then
    n=$(find js_results -name 'leaf_*_js_out.json' | wc -l | tr -d ' ')
    $G commit -q -m "server: JS-Nachrechnung Zwischenstand ($n JS-Ausgaben)" && $G push -q origin local-results && echo "$(date) gepusht: $n JS-Ausgaben"
  fi
}
while true; do
  collect
  ssh -o BatchMode=yes s17 'grep -q FERTIG /root/s17/jsx/js_run.log' && { collect; echo "$(date) JS-Lauf fertig"; break; }
  sleep 3600
done
