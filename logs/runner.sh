#!/bin/bash
# keeps at most $1 search processes running; starts queued jobs from logs/queue.txt in order
MAXP=${1:-4}
cd /home/user/discovery/src
while true; do
  running=$(pgrep -f "python3 (sweep|deep)" | wc -l)
  if [ $running -lt $MAXP ] && [ -s ../logs/queue.txt ]; then
    line=$(head -1 ../logs/queue.txt); sed -i 1d ../logs/queue.txt
    name=${line%%|*}; cmd=${line#*|}
    echo "$(date -u +%H:%M:%S) start $name: $cmd" >> ../logs/runner.log
    (env QTBIN=qtd2 OMP_NUM_THREADS=1 sh -c "exec env $cmd" > ../logs/$name.out 2> ../logs/$name.err &)
    sleep 3; continue
  fi
  [ -s ../logs/queue.txt ] || { echo "$(date -u +%H:%M:%S) queue empty" >> ../logs/runner.log; break; }
  sleep 15
done
