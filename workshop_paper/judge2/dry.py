import os,csv,json,sys
import analyse
W=os.environ['W']; f={'edits192':'earlier_facts_review/ratings_192_edits.csv','study1':'study1_rerun/ratings.csv','study2':'study2_rerun/ratings.csv','earlier':'earlier_facts_review/ratings.csv'}
sc=[dict(set=s,row=z['row'],score=float(z['final'])) for s,p in f.items() for z in csv.DictReader(open(W+'/'+p))]
O=analyse.main(sc,lambda *a:None)
assert abs(O['rho'][0]-1)<1e-9 and {p[2] for p in O['picks']}=={5}; assert all(O[s]['full']['gap']==(0,0,0) or max(map(abs,O[s]['full']['gap']))<1e-12 for s in ('study1','study2','earlier'))
print('dry run passes',[O[s]['full']['rated'] for s in ('study1','study2','earlier')],[O[s]['additions']['rated'] for s in ('study1','study2','earlier')],O['left out 192'])
