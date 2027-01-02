"""PLAN_RATING.md. 'check' compares raters and writes the tie sheet; 'score' locks the labels and analyses them."""
import os,sys,csv,json,hashlib; sys.path.insert(0,os.environ['S']+'/reanalysis')
from held import boot
S,W,G=os.environ['S'],os.environ['W'],os.environ['G']; H=W+'/study2_rerun/'; ex=[json.loads(l) for l in open(G+'/data/length_v1.jsonl')]; raw=json.load(open(H+'answers.json')); k={z['row']:z for z in json.load(open(S+'/labkey/key_s2.json'))}
rd=lambda p:{a:(int(b),c.strip()) for a,b,c in csv.reader(open(p))}; A,B={},{}
def load():
    for i in (1,2,3): A.update(rd(f'{S}/labout/TA{i}.csv')); B.update(rd(f'{S}/labout/TB{i}.csv'))
    assert set(A)==set(B)==set(k)
    for d in (A,B): assert all((v==1)==(c=='-') for v,c in d.values()),[r for r,(v,c) in d.items() if (v==1)!=(c=='-')]
def check():
    D=[r for r in sorted(A) if A[r][0]!=B[r][0]]; n=len(A); p=sum(v for v,_ in A.values())/n; q=sum(v for v,_ in B.values())/n; po=1-len(D)/n; pe=p*q+(1-p)*(1-q); print('rows',n,'agree',n-len(D),'kappa',round((po-pe)/(1-pe),4))
    with open(S+'/lab/s2_tie.txt','w') as f:
        for r in D: e=ex[k[r]['i']]; f.write(f"### {r}\nQUESTION: {e['question']}\nPASSAGE: {e['context']}\nANSWER: {k[r]['answer'] or '(empty)'}\n\n")
    print('ties',len(D),D)
def analyse(fin,show=print):
    sc={(z['id'],z['model']):z for z in json.load(open(H+'scores.json')) if z['view']=='long'}; row={(z['i'],z['answer']):r for r,z in k.items()}; F=[e['fact_id'] for e in ex]; O={}
    L={m:[fin[row[i,r['long'].strip()]] for i,r in enumerate(raw[m])] for m in raw}; full={m:[float(v) for v,_ in L[m]] for m in L}; loose={m:[float(v==1 or c=='U') for v,c in L[m]] for m in L}
    for c in ('all','supporting','insufficient','contradicting'): O['count',c]=[int(sum(x for x,e in zip(full[m],ex) if c in ('all',e['condition']))) for m in ('base','winner')]
    show('rated correct',{c[1]:v for c,v in O.items()},'published 191/149, 143/9/39 and 141/6/2')
    for m_,g in (('full',full),('additions',loose)):
        O['loss',m_]=boot([b-a for a,b in zip(g['base'],g['winner'])],F); O['n',m_]=[int(sum(g[m])) for m in ('base','winner')]; show(m_,O['n',m_],[round(100*z,2) for z in O['loss',m_]])
        for v in ('checker_v3','checker_v2'):
            s={m:[sc[e['id'],m][v] for e in ex] for m in raw}; fp=[int(sum(a>b for a,b in zip(s[m],g[m]))) for m in ('base','winner')]; ff=[int(sum(a<b for a,b in zip(s[m],g[m]))) for m in ('base','winner')]
            gap=boot([(sb-sa)-(gb-ga) for sa,sb,ga,gb in zip(s['base'],s['winner'],g['base'],g['winner'])],F); fpd=boot([float(sb>gb)-float(sa>ga) for sa,sb,ga,gb in zip(s['base'],s['winner'],g['base'],g['winner'])],F); O[v,m_]=dict(fp=fp,ff=ff,gap=gap,fpd=fpd); show('  ',v,m_,'undeserved passes',fp,'undeserved fails',ff,'gap',[round(100*z,2) for z in gap],'pass change',[round(100*z,2) for z in fpd])
    return O
def final():
    return {r['row']:(int(r['final']),r['final_reason']) for r in csv.DictReader(open(H+'ratings.csv'))}
if __name__=='__main__':
    load()
    if sys.argv[1]=='check': check()
    else:
        C=rd(S+'/labout/TC.csv') if os.path.exists(S+'/labout/TC.csv') else {}; assert set(C)=={r for r in A if A[r][0]!=B[r][0]}
        with open(H+'ratings.csv','x',newline='') as f:
            w=csv.writer(f); w.writerow(['row','id','passage_type','models','answer','rater_a','reason_a','rater_b','reason_b','tiebreak','final','final_reason'])
            for r in sorted(A): z=k[r]; fi=C.get(r,A[r]); w.writerow([r,ex[z['i']]['id'],ex[z['i']]['condition'],'|'.join(z['arms']),z['answer'],*A[r],*B[r],C[r][0] if r in C else '',*fi])
        print('locked',hashlib.sha256(open(H+'ratings.csv','rb').read()).hexdigest()[:16]); analyse(final())
        for n,d in (('rater A alone',A),('rater B alone',B)): print(n); analyse(d,lambda *a:print(*a) if a[0] in ('rated correct','full') else None)
