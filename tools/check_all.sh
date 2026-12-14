#!/bin/sh
# Recount the minimum distance of every generator matrix under codes/ with the independent checker
# (verify/mindist enumerates every codeword).  The expected distance is the number after "_d" in the file name.
cd "$(dirname "$0")/.." || exit 1
[ -x verify/mindist ] || { echo "verify/mindist is missing: run make first"; exit 1; }
fail=0
for f in codes/*.mat codes/corollaries/*.mat codes/rediscoveries/*.mat; do
  [ -f "$f" ] || continue
  want=$(basename "$f" .mat | sed 's/.*_d//')
  out=$(./verify/mindist < "$f")
  got=$(printf '%s\n' "$out" | sed -n 's/^MINIMUM_DISTANCE=\([0-9]*\).*/\1/p')
  k=$(head -1 "$f" | cut -d' ' -f3)
  if [ "$got" = "$want" ] && printf '%s\n' "$out" | grep -q "^rank=$k (k=$k)"; then echo "ok    $f  d=$got"; else echo "FAIL  $f  expected d=$want, counted d=$got"; fail=1; fi
done
[ $fail = 0 ] && echo "every code has the minimum distance its file name states" || echo "SOME CODES FAILED"
exit $fail
