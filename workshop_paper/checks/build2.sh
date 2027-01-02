#!/bin/zsh
# build both versions at the same time
: "${S:?set S to a scratch folder}"
for m in true false; do ( $S/build.sh $m > $S/b_$m.log 2>&1 ) & done; wait
for m in true false; do echo "== drafttrue=$m"; cat $S/b_$m.log; done
