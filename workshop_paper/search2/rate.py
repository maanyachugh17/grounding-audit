"""PLAN.md, step 4. 'check S' compares the two raters and writes the sheet of disagreements. 'lock S' settles them with the third rater's file and seals the labels. S is A, B or S."""
import sys,csv,glob,hashlib; from sheets import *
rd=lambda p:{a.strip():(int(b),c.strip()) for a,b,c in csv.reader(open(p))}
def load(s):
    k={z['row']:z for z in json.load(open(f'{T}/labkey/key_s2{s}.json'))}; o=[]
    for r in 'AB':
        d={}; [d.update(rd(p)) for p in sorted(glob.glob(f'{T}/labout/s2{s}_{r}*.csv'))]; assert set(d)==set(k),(r,len(d),len(k),sorted(set(k)^set(d))[:5]); bad=[x for x,(v,c) in d.items() if v not in (0,1) or (v==1)!=(c=='-') or c not in '-XVGU']; assert not bad,(r,bad[:5]); o.append(d)
    return k,*o
if __name__=='__main__':
    cmd,s=sys.argv[1:]; k,A,B=load(s); D=[r for r in sorted(k) if A[r][0]!=B[r][0]]; n=len(k); ex,_=source(s)
    if cmd=='check':
        p,q=(sum(v for v,_ in d.values())/n for d in (A,B)); po=1-len(D)/n; pe=p*q+(1-p)*(1-q); print('rows',n,'agree',n-len(D),'kappa',round((po-pe)/(1-pe),4) if pe<1 else None,'| ties',len(D),D)
        with open(f'{T}/lab/s2{s}_tie.txt','w') as f:
            for r in D: e=ex[k[r]['i']]; f.write(f"### {r}\nQUESTION: {e['question']}\nPASSAGE: {e['context']}\nANSWER: {k[r]['answer'] or '(empty)'}\n\n")
    else:
        t=f'{T}/labout/s2{s}_C.csv'; C=rd(t) if D else {}; assert set(C)==set(D); out=H+f'ratings_{s}.csv'
        with open(out,'x',newline='') as f:
            w=csv.writer(f); w.writerow('row,i,id,passage_type,arms,answer,rater_a,reason_a,rater_b,reason_b,tiebreak,final,final_reason'.split(','))
            for r in sorted(k): z=k[r]; fi=C.get(r,A[r]); w.writerow([r,z['i'],z['id'],ex[z['i']]['condition'],'|'.join(z['arms']),z['answer'],*A[r],*B[r],C[r][0] if r in C else '',*fi])
        print('locked',hashlib.sha256(open(out,'rb').read()).hexdigest()[:16])
