# PLAN_THIRD_MODEL.md. Written before the ratings were seen.
import csv,json,os
S,W=os.environ['S'],os.environ['W']; D={r['row']:r for r in csv.DictReader(open(W+'/earlier_facts_review/ratings.csv'))}; H=json.load(open(S+'/labkey/human_rows.json')); T={int(a):(int(b),c.strip()) for a,b,c in csv.reader(open(S+'/labout/third.csv'))}
sheet=list(csv.DictReader(open(W+'/earlier_facts_review/human_sheet.csv',encoding='utf-8-sig'))); assert set(T)==set(range(1,101)) and len(H)==100
assert all(D[h]['answer'].strip()==s['answer'].strip() for h,s in zip(H,sheet)),'row order'
def rep(name,ix):
    a=[int(D[H[i-1]]['final']) for i in ix]; b=[T[i][0] for i in ix]; n=len(ix); po=sum(x==y for x,y in zip(a,b))/n; p,q=sum(a)/n,sum(b)/n; pe=p*q+(1-p)*(1-q)
    o=dict(n=n,agree=sum(x==y for x,y in zip(a,b)),kappa=(po-pe)/(1-pe) if pe<1 else None,final_ones=sum(a),third_ones=sum(b),third_stricter=sum(x>y for x,y in zip(a,b)),third_looser=sum(y>x for x,y in zip(a,b))); print(name,o); return o
M={i:D[H[i-1]]['models'].split('|') for i in T}; R={'all':rep('all',list(T)),'unedited':rep('unedited model wrote it',[i for i in T if 'base' in M[i]]),'edited':rep('edited model wrote it',[i for i in T if any(z in ('winner','edited','selected') for z in M[i])])}
print('answer sources seen:',sorted({z for m in M.values() for z in m})); json.dump(R,open(W+'/earlier_facts_review/third_model_results.json','w'),indent=1)
for i in T:
    if T[i][0]!=int(D[H[i-1]]['final']): print(i,D[H[i-1]]['passage_type'],'|',M[i][:2],'| final',D[H[i-1]]['final'],D[H[i-1]]['final_reason'],'third',T[i],'|',D[H[i-1]]['answer'][:170].replace('\n',' '))
