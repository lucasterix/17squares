until grep -q "RESULT\|Error\|Traceback" log_profhi_23_2.txt && grep -q "RESULT\|Error\|Traceback" log_profhi_15_2.txt && grep -q "RESULT\|Error\|Traceback" log_profhi_15_3.txt; do sleep 5; done
grep -h "RESULT\|Error" log_profhi_*.txt
