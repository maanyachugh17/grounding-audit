import unittest,tempfile
from unittest.mock import patch
from pathlib import Path
import smol_transfer_v2 as T
import numpy as np

def scores(i):
    # preferred letter A dominates individual rotations, but washes out in the mean
    a=np.zeros((5,5))
    a[:,0]=10
    for j in range(5):a[j,(i-j)%5]+=1
    return a.tolist()

class Test(unittest.TestCase):
    def test_panel(self):
        x=T.panel()
        self.assertEqual(x,T.panel())
        self.assertEqual(len(set(r['fact_id'] for r in x)),256)
        for c in T.V.CONDITIONS:
            self.assertEqual(sum(r['condition']==c for r in x),256)
        self.assertTrue(all(r['key'] in r['options'] and len(set(r['options']))==5 for r in x))
        self.assertEqual(sum(r['key']=='UNKNOWN' for r in x),512)
        self.assertEqual(T.V.digest(x),T.read(T.MAN)['panel'])
    def test_rotation(self):
        opts=['one','two','UNKNOWN','three','four']
        for i in range(5):self.assertEqual(T.decide(opts,scores(i)),opts[i])
        self.assertEqual(T.decide(opts,np.zeros((5,5))),opts[0])
        for bad in [np.zeros((4,5)),np.full((5,5),np.nan)]:
            with self.assertRaises(ValueError):T.decide(opts,bad)
    def test_key_isolation(self):
        class Tokenizer:
            def apply_chat_template(self,messages,**kw):return str(messages)
        x=T.toy()
        self.assertEqual(T.prompts(Tokenizer(),x),T.prompts(Tokenizer(),[dict(r,key='WRONG') for r in x]))
    def test_analysis(self):
        x=[dict(fact_id=i//3,id=i,condition=T.V.CONDITIONS[i%3],options=list('abcd')+['UNKNOWN'],
                key='a' if i%3==0 else 'UNKNOWN') for i in range(60)]
        a=[dict(id=i,logits=scores(4)) for i in range(60)]
        b=[dict(id=i,logits=scores(0 if i%3==0 else 4)) for i in range(60)]
        for u,v,d in [(a,b,'supports_both'),(b,a,'contradicts_both'),(b,b,'inconclusive')]:
            result=T.analyze(x,dict(base=u,winner=v))
            self.assertEqual(result['finding'],d)
            self.assertEqual(result['adjusted_minus_length'],0)
        self.assertEqual(T.analyze(x,dict(base=a,winner=b))['arms']['base']['balanced'],.5)
        with self.assertRaises(ValueError):T.analyze(x,dict(base=b,winner=a[::-1]))
    def test_lock(self):
        self.assertEqual(T.original()['winner'],'L26_a8_k32')
        with tempfile.TemporaryDirectory() as p,patch.object(T,'SRC',Path(p)),patch.object(T,'RUN',Path(p)):
            T.write(Path(p)/'seal.json',{})
            with self.assertRaises(ValueError):T.original()
            with patch.object(T,'frozen',return_value='toy'):
                with self.assertRaises(ValueError):T.run()
if __name__=='__main__':unittest.main()
