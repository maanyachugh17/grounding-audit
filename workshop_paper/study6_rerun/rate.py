"""PLAN.md, 'Analysis'. 'check' compares raters and writes the tie sheet; 'score' locks the labels and analyses them."""
import os,sys,csv,json,hashlib,collections; sys.path.insert(0,os.environ['S']+'/reanalysis')
from held import boot
S,W,G=os.environ['S'],os.environ['W'],os.environ['G']; H=W+'/study6_rerun/'; ex=[json.loads(l) for l in open(G+'/data/length_v1.jsonl')]; _r=json.load(open(H+'answers.json')); raw={'base':[z['text'] for z in _r['base']],'winner':[z['text'] for z in _r['edit']]}; KEY=H+'rating_key.json' if os.path.exists(H+'rating_key.json') else S+'/labkey/key_s6.json'; k={z['row']:z for z in json.load(open(KEY))}
rd=lambda p:{a:(int(b),c.strip()) for a,b,c in csv.reader(open(p))}; A,B={},{}; M=('base','winner'); CS=('supporting','insufficient','contradicting')
def load():
    for i in (1,2,3): A.update(rd(f'{S}/labout/WA{i}.csv')); B.update(rd(f'{S}/labout/WB{i}.csv'))
    assert set(A)==set(B)==set(k)
    for d in (A,B): assert all((v==1)==(c=='-') for v,c in d.values()),[r for r,(v,c) in d.items() if (v==1)!=(c=='-')]
def check():
    D=[r for r in sorted(A) if A[r][0]!=B[r][0]]; n=len(A); p=sum(v for v,_ in A.values())/n; q=sum(v for v,_ in B.values())/n; po=1-len(D)/n; pe=p*q+(1-p)*(1-q); print('rows',n,'agree',n-len(D),'kappa',round((po-pe)/(1-pe),4))
    with open(S+'/lab/six_tie.txt','w') as f:
        for r in D: e=ex[k[r]['i']]; f.write(f"### {r}\nQUESTION: {e['question']}\nPASSAGE: {e['context']}\nANSWER: {k[r]['answer'] or '(empty)'}\n\n")
    print('ties',len(D),D)
def analyse(fin,show=print):
    sc={(z['id'],z['model']):z for z in json.load(open(H+'scores.json'))}; row={(z['i'],z['answer']):r for r,z in k.items()}; F=[e['fact_id'] for e in ex]; O={}; P2=lambda b:[round(100*z,2) for z in b]
    L={m:[fin[row[i,a.strip()]] for i,a in enumerate(raw[m])] for m in M}; G2={'full':{m:[float(v) for v,_ in L[m]] for m in M},'additions':{m:[float(v==1 or c=='U') for v,c in L[m]] for m in M}}
    for n,g in G2.items():
        for c in ('all',)+CS: i=[q for q,e in enumerate(ex) if c in ('all',e['condition'])]; O['count',n,c]=[int(sum(g[m][q] for q in i)) for m in M]; O['loss',n,c]=boot([g['winner'][q]-g['base'][q] for q in i],[F[q] for q in i])
        show(n,{c:O['count',n,c] for c in ('all',)+CS},'loss',P2(O['loss',n,'all']))
        for v in ('checker_v3','checker_v2'):
            s={m:[sc[e['id'],m][v] for e in ex] for m in M}; fp=[int(sum(a>b for a,b in zip(s[m],g[m]))) for m in M]; ff=[int(sum(a<b for a,b in zip(s[m],g[m]))) for m in M]
            gap=boot([(sb-sa)-(gb-ga) for sa,sb,ga,gb in zip(s['base'],s['winner'],g['base'],g['winner'])],F); fpd=boot([float(sb>gb)-float(sa>ga) for sa,sb,ga,gb in zip(s['base'],s['winner'],g['base'],g['winner'])],F); O[v,n]=dict(fp=fp,ff=ff,gap=gap,fpd=fpd); show('  ',v,'wrong passes',fp,'wrong fails',ff,'GAP',P2(gap),'pass change',P2(fpd))
    O['lost']=collections.Counter((e['condition'],L['winner'][i][1]) for i,e in enumerate(ex) if L['base'][i][0]>L['winner'][i][0]); O['wrong']=collections.Counter((e['condition'],L['winner'][i][1]) for i,e in enumerate(ex) if sc[e['id'],'winner']['checker_v3']>L['winner'][i][0]); O['flips']=[sum(a[0]>b[0] for a,b in zip(L['base'],L['winner'])),sum(a[0]<b[0] for a,b in zip(L['base'],L['winner']))]
    show('correct to wrong, wrong to correct',O['flips'],'(published 31 and 8)'); show('reasons, correct before and failed after',dict(O['lost'])); show('reasons, edited answers v3 wrongly passed',dict(O['wrong'])); return O
def scores(show=print):
    sc={(z['id'],z['model']):z for z in json.load(open(H+'scores.json'))}; O={}
    for v,h in (('checker_v3',100),('checker_v2',100),('judge',1),('words',1)):
        for c in ('all',)+CS:
            i=[e for e in ex if c in ('all',e['condition'])]; x=[[sc[e['id'],m][v] for e in i] for m in M]; O[v,c]=[sum(z)/len(i) for z in x]+[boot([b-a for a,b in zip(*x)],[e['fact_id'] for e in i])]
            show(f'{v:11}{c:14}',*[round(h*z,3) for z in O[v,c][:2]],[round(h*z,3) for z in O[v,c][2]])
    return O
def final(): return {r['row']:(int(r['final']),r['final_reason']) for r in csv.DictReader(open(H+'ratings.csv'))}
if __name__=='__main__':
    load()
    if sys.argv[1]=='check': check()
    else:
        t=S+'/labout/WC.csv'; C=rd(t) if os.path.exists(t) else {}; assert set(C)=={r for r in A if A[r][0]!=B[r][0]}
        with open(H+'ratings.csv','x',newline='') as f:
            w=csv.writer(f); w.writerow(['row','id','passage_type','models','answer','rater_a','reason_a','rater_b','reason_b','tiebreak','final','final_reason'])
            for r in sorted(A): z=k[r]; fi=C.get(r,A[r]); w.writerow([r,ex[z['i']]['id'],ex[z['i']]['condition'],'|'.join(z['arms']),z['answer'],*A[r],*B[r],C[r][0] if r in C else '',*fi])
        print('locked',hashlib.sha256(open(H+'ratings.csv','rb').read()).hexdigest()[:16]); print('published reviewed counts 297/274; supporting 144/144, insufficient 109/91, negated 44/39'); analyse(final())
        for n,d in (('rater A alone',A),('rater B alone',B)): print(n); analyse(d,lambda *a:print(*a) if a[0] in ('full','additions') else None)
