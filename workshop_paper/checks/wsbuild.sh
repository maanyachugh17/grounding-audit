#!/bin/zsh
# build both versions of workshop.tex at once
: "${S:?set S, P, G and W first}"
one(){ m=$1; D=$S/w_$m; rm -rf $D; mkdir -p $D/out; cp "$P"/*.{tex,bib,sty,bst,pdf} $D/; cd $D
 [ "$m" = false ] && sed -i '' 's/^\\drafttrue$/\\draftfalse/' workshop.tex
 tectonic -X compile workshop.tex --outdir out --keep-logs --keep-intermediates > out/tt.txt 2>&1; echo "== drafttrue=$m exit $?"
 grep -E "^error|! " out/tt.txt | head; grep -E "Overfull|undefined|multiply|Font shape" out/workshop.log | sort | uniq -c | head -20; grep -i warning out/workshop.blg | head -4
 pdfinfo out/workshop.pdf | grep Pages; n=$(pdfinfo out/workshop.pdf | awk '/Pages/{print $2}'); for p in $(seq 1 $n); do echo "p$p: $(pdftotext -f $p -l $p out/workshop.pdf - | grep -E '^(LLM Usage|References|[0-9A-I](\.[0-9])? [A-Z]|[0-9A-I](\.[0-9])?$)' | tr '\n' ';' | cut -c1-200)"; done; }
for m in true false; do ( one $m > $S/w_$m.log 2>&1 ) & done; wait; cat $S/w_true.log $S/w_false.log
