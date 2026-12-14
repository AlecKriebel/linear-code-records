#!/bin/bash
# keeps checking for improving records that GAP has not been started on, and runs them one at a time
# (the two tags still owned by the first gap_all.sh run are left to it)
cd "$(dirname "$0")/.."
while true; do
  tag=$(python3 - <<'PY'
import json, os
R = json.load(open('results/records.json'))
skip = {'q9_n75_k10_d52', 'q9_n115_k10_d84'}
todo = sorted((r['q'] ** r['k'], r['n'], t) for t, r in R.items() if r.get('improves') and r.get('rank_ok') and t not in skip and not os.path.exists(f'verify/gap/{t}.out'))
print(todo[0][2] if todo else '')
PY
)
  if [ -n "$tag" ]; then
    python3 verify/mat2gap.py results/$tag.mat verify/gap/$tag.g
    echo "$(date -u +%H:%M:%S) start $tag" >> verify/gap/log.txt
    timeout 5400 gap -q -b verify/gap/$tag.g > verify/gap/$tag.out 2>&1
    echo "$(date -u +%H:%M:%S) done $tag: $(grep GAPMINDIST verify/gap/$tag.out)" >> verify/gap/log.txt
  else
    sleep 30
  fi
done
