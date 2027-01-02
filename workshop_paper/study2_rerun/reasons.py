"""Not in PLAN_RATING.md: where checker v3 passed answers that the full reading failed, by passage type and reason."""
import os,sys,json,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from rate import *
def reasons():
    fin=final(); sc={(z['id'],z['model']):z for z in json.load(open(H+'scores.json')) if z['view']=='long'}; row={(z['i'],z['answer']):r for r,z in k.items()}; O={}
    for m in ('base','winner'):
        O[m]=collections.Counter((ex[i]['condition'],fin[row[i,r['long'].strip()]][1]) for i,r in enumerate(raw[m]) if sc[ex[i]['id'],m]['checker_v3']>fin[row[i,r['long'].strip()]][0])
    lost=collections.Counter((e['condition'],fin[row[i,raw['winner'][i]['long'].strip()]][1]) for i,e in enumerate(ex) if fin[row[i,raw['base'][i]['long'].strip()]][0]>fin[row[i,raw['winner'][i]['long'].strip()]][0]); return O,lost
if __name__=='__main__':
    O,l=reasons(); print(O); print('correct before, failed after',sum(l.values()),l)
