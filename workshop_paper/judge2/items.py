"""PLAN.md. Lists every answer our AI raters have labeled, once, with its question and passage."""
import os,csv,json
W,G=os.environ['W'],os.environ['G']; L=lambda f:{e['id']:e for e in map(json.loads,open(f'{G}/data/{f}.jsonl'))}
E={**L('examples'),**L('confirm_v1'),**L('length_v1')}
SETS=(('edits192','earlier_facts_review/ratings_192_edits.csv',517),('study1','study1_rerun/ratings.csv',549),('study2','study2_rerun/ratings.csv',738),('earlier','earlier_facts_review/ratings.csv',689))
def items():
    o=[]
    for s,f,n in SETS:
        r=list(csv.DictReader(open(f'{W}/{f}'))); assert len(r)==n
        for z in r: e=E[z['id']]; assert e['condition']==z['passage_type'],z['id']; o.append(dict(set=s,row=z['row'],id=z['id'],question=e['question'],passage=e['context'],answer=z['answer']))
    return o
if __name__=='__main__': I=items(); print(len(I),'answers'); print(json.dumps(I[0]))
