#!/usr/bin/env bash
# Reproduce every number in the Giuntella-Mazzonna replication, end to end.
set -e
cd "$(dirname "$0")"
mkdir -p output work
echo "### 1/6  county / timezone / sunset backbone"
python3 src/01_geo.py        2>&1 | tee output/01_geo.txt
echo "### 2/6  sleep measures from ATUS activity diaries"
python3 src/02_sleep.py      2>&1 | tee output/02_sleep.txt
echo "### 3/6  build analysis sample"
python3 src/03_sample.py     2>&1 | tee output/03_sample.txt
echo "### 4/6  replicate the paper (Tables 1, 2, A.1, A.11)"
python3 src/04_replicate.py  2>&1 | tee output/04_replicate.txt
echo "### 5/6  pre-specified models (H1 seasonal, H2 temporal, H3 mechanism)"
python3 src/05_models.py     2>&1 | tee output/05_models.txt
echo "### 6/6  extensions: all adults, teens, parents, work-from-home"
python3 src/06_extensions.py 2>&1 | tee output/06_extensions.txt
echo
echo "DONE. All results in output/"
