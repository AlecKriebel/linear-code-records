#!/bin/bash
# run GAP/GUAVA MinimumDistance on every improving record that has no GAP result yet (smallest first)
cd "$(dirname "$0")/.."
for tag in $(python3 - <<'PY'
import json
R=json.load(open('results/records.json'))
ok=[(r['q']**r['k'],t) for t,r in R.items() if r.get('improves') and r.get('rank_ok')]
print(' '.join(t for _,t in sorted(ok)))
PY
); do
  [ -s verify/gap/$tag.out ] && grep -q GAPMINDIST verify/gap/$tag.out && continue
  python3 verify/mat2gap.py results/$tag.mat verify/gap/$tag.g
  echo "$(date -u +%H:%M:%S) start $tag" >> verify/gap/log.txt
  timeout 5400 nice -n 5 gap -q -b verify/gap/$tag.g > verify/gap/$tag.out 2>&1
  echo "$(date -u +%H:%M:%S) done $tag: $(grep GAPMINDIST verify/gap/$tag.out)" >> verify/gap/log.txt
done
echo "$(date -u +%H:%M:%S) all done" >> verify/gap/log.txt
