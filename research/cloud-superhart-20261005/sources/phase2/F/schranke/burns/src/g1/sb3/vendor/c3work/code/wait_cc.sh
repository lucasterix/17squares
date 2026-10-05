until grep -q "CAP f\|Error\|Traceback" log_cc_12_0.8.txt; do sleep 5; done
tail -n 12 log_cc_12_0.8.txt
