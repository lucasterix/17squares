#!/bin/sh
# cons-frame census driver (CENSUS1); generated from campaigns/CENSUS1/prereg_CENSUS1.json. usage: sh census/run_census1.sh A|B|C
cd "$(dirname "$0")/.."
case "$1" in
  A) node fe_search_v2.js --stratum 2,1,1,2/1111 --family feu --seed 6101 --first 0 --starts 200 --coreBand 20 --out census1/K1 --retainBase census1/ret --tag CEN1K1 --quiet && node fe_search_v3.js --stratum 2,1,1,2/1111 --family feu --seed 6106 --first 0 --starts 100 --coreBand 10 --coreBandMax 34 --out census1/K6 --retainBase census1/ret --tag CEN1K6 --quiet ;;
  B) node fe_search_v2.js --stratum 2,2,2,1/1111 --family feu --seed 6102 --first 0 --starts 150 --coreBand 20 --out census1/K2 --retainBase census1/ret --tag CEN1K2 --quiet && node fe_search_v2.js --stratum 3,2,1,1/1011 --family feu --seed 6103 --first 0 --starts 150 --coreBand 20 --out census1/K3 --retainBase census1/ret --tag CEN1K3 --quiet && node fe_search_v3.js --stratum 1,1,1,1/1111 --family feu --seed 6107 --first 0 --starts 100 --coreBand 10 --coreBandMax 34 --out census1/K7 --retainBase census1/ret --tag CEN1K7 --quiet ;;
  C) node fe_search_v2.js --stratum 4,1,1,1/0011 --family feu --seed 6104 --first 0 --starts 150 --coreBand 20 --out census1/K4 --retainBase census1/ret --tag CEN1K4 --quiet && node fe_search_v2.js --stratum 1,1,1,1/1111 --family feu --seed 6105 --first 0 --starts 120 --coreBand 20 --out census1/K5 --retainBase census1/ret --tag CEN1K5 --quiet ;;
esac
