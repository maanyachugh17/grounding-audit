"""Added after the ratings. Seven answers say the information is missing and then name an example, as in "(e.g., Honolulu)". The raters passed four and failed three.
Counts all seven as correct, then all seven as wrong."""
import sys,io,csv,re,os,contextlib; sys.argv=['x','none']
import rate
L=rate.final(); eg=[r for r,z in rate.k.items() if re.search(r'e\.g\.',z['answer'])]; assert len(eg)==7; arms={r:rate.k[r]['arms'] for r in eg}; print('rows and models',arms)
for nm,v in (('as rated',None),('all seven correct',(1,'-')),('all seven wrong',(0,'G'))):
    f=dict(L); f.update({r:v for r in eg} if v else {}); O=rate.analyse(f,lambda *a:None)
    print(nm,{m:(O['count',m,'all'],[round(100*x,2) for x in O['loss',m,'all']],'gap v3',[round(100*x,2) for x in O['checker_v3',m]['gap']]) for m in ('full','additions')})
