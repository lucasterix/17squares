until grep -q "RESULT\|Error\|Traceback" log_pp13.txt; do sleep 10; done
grep -h "STAGE\|RESULT\|Error" log_pp13.txt
