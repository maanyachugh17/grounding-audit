"""Not in either plan. Edited answers that checker v3 passed and the reading failed for reason G: do they contain the true value?"""
import os,json,csv,unicodedata
W,G=os.environ['W'],os.environ['G']; nz=lambda s:''.join(c for c in unicodedata.normalize('NFD',s) if not unicodedata.combining(c)).lower().replace('.','').replace(' ','')
NO_VALUE={'c1':{'Jane Austen'}}   # one answer calls the author "an unnamed researcher", read by hand
def named(st,data,view):
    ex={json.loads(l)['id']:json.loads(l) for l in open(f'{G}/data/{data}.jsonl')}; s={(z['id'],z['model']):z for z in json.load(open(f'{W}/{st}/scores.json')) if view is None or z['view']==view}
    R=[r for r in csv.DictReader(open(f'{W}/{st}/ratings.csv')) if 'winner' in r['models'].split('|') and r['final']=='0' and r['final_reason']=='G' and s[r['id'],'winner']['checker_v3']==1]
    true=[r for r in R if nz(ex[r['id']]['gold_answer']) in nz(r['answer'])]; none=[r for r in R if 'unnamed researcher' in r['answer']]; return dict(total=len(R),true_value=len(true),no_value=len(none),false_value=len(R)-len(true)-len(none))
if __name__=='__main__':
    print(named('study1_rerun','confirm_v1',None),named('study2_rerun','length_v1','long'))
    ex={json.loads(l)['id']:json.loads(l) for l in open(f'{G}/data/confirm_v1.jsonl')}; L=[json.loads(l)['id'] for l in open(f'{G}/data/confirm_v1.jsonl')]; raw=json.load(open(W+'/study1_rerun/answers.json')); s={(z['id'],z['model']):z for z in json.load(open(W+'/study1_rerun/scores.json'))}; rt={(r['id'],m):(r['final'],r['final_reason']) for r in csv.DictReader(open(W+'/study1_rerun/ratings.csv')) for m in r['models'].split('|')}
    for i,q in enumerate(L):
        if ex[q]['condition']=='insufficient' and any(z in ex[q]['question'] for z in ('School of Athens','Post-it','Stranger','Nighthawks')): print('\n',ex[q]['question'],'\n P:',ex[q]['context']); [print('  ',m,s[q,m]['checker_v3'],round(s[q,m]['judge'],3),rt[q,m],len(raw[m][i].split()),'|',raw[m][i]) for m in raw]
