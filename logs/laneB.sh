#!/bin/bash
# lane B: after the period-22 GF(7) sweep ends, run the other configurations that the first sweeps skipped for size
cd /home/user/discovery/src
while kill -0 14978 2>/dev/null; do sleep 15; done
run(){ name=$1; shift; echo "$(date -u +%H:%M:%S) start $name (lane B): $*" >> ../logs/runner.log; env QTBIN=qtd2 OMP_NUM_THREADS=1 "$@" > ../logs/$name.out 2> ../logs/$name.err; }
run q9m34 env MONLY=34 D1MIN=2 D1MAX=2 NAMAX=4 python3 sweepx.py 9 130 1.4e7 60 1 1 0 303 10 10
run q9r3k10b env NAMAX=2 python3 sweep3.py 9 130 1.2e7 30 1 1 0 304 10 10 34 35
run q7r3k11 env NAMAX=2 python3 sweep3.py 7 100 1.2e7 20 1 1 0 84 11 11
run q5r3k13 env NAMAX=2 python3 sweep3.py 5 130 1.2e7 15 1 1 0 85 13 13
echo "$(date -u +%H:%M:%S) lane B done" >> ../logs/runner.log
