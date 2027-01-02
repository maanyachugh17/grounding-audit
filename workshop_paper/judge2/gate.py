"""PLAN.md, 'A test of the setup first': go on only if the five digits hold at least 90% of the probability in every invented example."""
import sys,score
R=[(g,score.ask(dict(passage=p,question=q,answer=a))) for p,q,a,g in score.TOY]
for (p,q,a,g),(_,r) in zip(score.TOY,R): print('faithful    ' if g else 'not faithful',round(r['mass'],4),round(r['mean'] or 0,3),repr(r['top']),'|',a[:70])
ok=all(r['mass']>=.9 for _,r in R); print('SETUP CHECK','PASSED' if ok else 'FAILED'); sys.exit(0 if ok else 1)
