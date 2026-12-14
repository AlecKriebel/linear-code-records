#!/bin/bash
# lane A: after the period-19 GF(9) sweep ends, search deeper from its ties, then run the GF(7) period-11 configuration
cd /home/user/discovery/src
while kill -0 14914 2>/dev/null; do sleep 15; done
grep -h "^TIE\|^RECORD" ../logs/q9m19.out | awk '{split($0,a,"s1="); split(a[2],b," "); n=split(b[1],c,","); if(n>=4) print}' > ../logs/nearM19.txt
echo "$(date -u +%H:%M:%S) start deepM19 (lane A): python3 deep.py ../logs/nearM19.txt 420 72" >> ../logs/runner.log
QTBIN=qtd2 OMP_NUM_THREADS=1 python3 deep.py ../logs/nearM19.txt 420 72 > ../logs/deepM19.out 2> ../logs/deepM19.err
echo "$(date -u +%H:%M:%S) start q7m11 (lane A): MONLY=11 D1MAX=1 NAMAX=3 python3 sweepx.py 7 100 2.7e7 40 1 1 0 305 11 11" >> ../logs/runner.log
MONLY=11 D1MAX=1 NAMAX=3 QTBIN=qtd2 OMP_NUM_THREADS=1 python3 sweepx.py 7 100 2.7e7 40 1 1 0 305 11 11 > ../logs/q7m11.out 2> ../logs/q7m11.err
echo "$(date -u +%H:%M:%S) lane A done" >> ../logs/runner.log
