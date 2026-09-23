#!/bin/zsh
# sequential staged driver runs (moving-0 shard); each stage appends to certs/<level>_summary.json
# spec forms:  FILE:SECS:LOG            (a --select file, level mpairs)
#              cover:SI,SI,..:SECS:LOG  (select file generated now by cover.py for those si)
#              LEVEL=FILE:SECS:LOG      (other level, e.g. mcpairs=FILE)
cd "$(dirname "$0")"
ONLY=0,4,12,14,21,28,34,49,51,69,110,113,121,131,134,136,141,145,150,152,156,160,162,163,170,176,179,184,185,187,188,189
run() { # $1 level $2 select file, $3 seconds, $4 log
  echo "START $1 $2 $3 $(date)" >> stages.log
  C14X_JOB_SECONDS=$3 /opt/homebrew/bin/python3 "$PWD/c14x_run.py" $1 --fdomain --same-first --select $2 --only $ONLY --procs 2 --depth 12 > $4 2>&1
  echo "END $1 $2 $(date)" >> stages.log
}
for spec in "$@"; do
  parts=(${(s.:.)spec})
  if [[ $parts[1] == cover ]]; then
    f=sel_cover_${parts[4]%.log}.json
    /opt/homebrew/bin/python3 cover.py $f --si ${parts[2]} >> stages.log 2>&1
    run mpairs $f $parts[3] $parts[4]
  elif [[ $parts[1] == *=* ]]; then
    run ${parts[1]%%=*} ${parts[1]#*=} $parts[2] $parts[3]
  else
    run mpairs $parts[1] $parts[2] $parts[3]
  fi
done

