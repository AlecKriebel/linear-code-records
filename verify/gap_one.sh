#!/bin/bash
# run GAP/GUAVA MinimumDistance on the given record tags (one after the other)
cd "$(dirname "$0")/.."
for tag in "$@"; do
  [ -s verify/gap/$tag.out ] && grep -q GAPMINDIST verify/gap/$tag.out && continue
  python3 verify/mat2gap.py results/$tag.mat verify/gap/$tag.g
  echo "$(date -u +%H:%M:%S) start $tag" >> verify/gap/log.txt
  timeout 5400 gap -q -b verify/gap/$tag.g > verify/gap/$tag.out 2>&1
  echo "$(date -u +%H:%M:%S) done $tag: $(grep GAPMINDIST verify/gap/$tag.out)" >> verify/gap/log.txt
done
