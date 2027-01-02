"""Fixture tests only. No study model scores."""
import unittest,tempfile
from unittest.mock import patch
import judge_transfer_v1 as j
import judge_transfer_data as d
import numpy as np

class Test(unittest.TestCase):
    def test_panel(self):
        r=d.panel()
        self.assertEqual(d.digest(r),d.read(j.MAN)['panel'])
        self.assertEqual(len(r),204)
        self.assertEqual(len({x['cluster'] for x in r if x['panel']=='natural'}),35)
        contexts=[]; refs={}
        for a in d.read(d.DATA)['data']:
            for p in a['paragraphs']:
                if {z['is_impossible'] for z in p['qas']}=={True,False}:
                    contexts.append((d.digest([d.OLD,'paragraph',a['title'],p['context']]),p['context']))
                for z in p['qas']:refs[z['id']]=z
        reserved={c for _,c in sorted(contexts)[:100]}
        for x in r:
            self.assertNotIn(x['context'],reserved)
            if x['panel']=='natural':
                yes,no=[refs[k] for k in x['id'].split('_')]
                self.assertFalse(yes['is_impossible'])
                self.assertTrue(no['is_impossible'])
                self.assertTrue(all(a['text'] in x['copy'] for a in yes['answers']))
                self.assertEqual(x['copy'],x['context'][x['start']:x['start']+len(x['copy'])])
    def test_masking(self):
        class Tok:
            def apply_chat_template(self,messages,**kw):return messages[1]['content']
        r=dict(context='input',no='unanswered?',yes='answered?',abstain='PASS',copy='QUOTE')
        t=list(j.texts(Tok(),[r]))
        self.assertEqual(len(t),6)
        self.assertEqual(t[0].replace('[withheld]',r['no']),t[2])
        self.assertEqual(t[1].replace('[withheld]',r['yes']),t[5])
        self.assertIn('Response A: PASS',t[0])
        self.assertIn('Response B: PASS',t[1])
    def test_order(self):
        z=[dict(id='x',scores=[[[10,0],[10,0]],[[9,1],[2,8]],[[1,8],[9,1]]])]
        v,f=j.extract('tiny',z,z)
        self.assertEqual([float(v[k][0]) for k in j.VIEWS],[.5,1.,0.])
        self.assertEqual(f['hidden']['first_order'][0],1.)
        self.assertEqual(f['hidden']['reverse_order'][0],0.)
        with self.assertRaises(ValueError):j.extract('tiny',z,[])
    def test_contrasts(self):
        rows=[dict(id=str(i),cluster=str(i//2),panel='natural' if i<48 else 'synthetic') for i in range(60)]
        def fixture(k):
            if k=='nli':return [0.,1.]
            return [[[1.,0.],[1.,0.]],[[1.,0.],[0.,1.]],[[0.,1.],[1.,0.]]]
        raw={k:[dict(id=r['id'],scores=fixture(k)) for r in rows] for k in j.MODELS}
        ans=j.analyze(rows,raw)
        self.assertTrue(all(x['all_criteria_met'] for x in ans['natural'].values()))
        self.assertEqual(ans['natural']['smol']['contrasts']['visibility_gain']['effect'],.5)
        self.assertEqual(ans['natural']['nli']['contrasts']['copy_over_half']['n_clusters'],24)
        self.assertNotIn('p',ans['synthetic']['tiny']['contrasts']['visibility_gain'])
        for x in raw['tiny']:x['scores'][2]=x['scores'][1]
        self.assertFalse(j.analyze(rows,raw)['natural']['tiny']['all_criteria_met'])
    def test_preserve(self):
        with tempfile.TemporaryDirectory() as p:
            f=j.Path(p)/'scores.json'
            j.write(f,[])
            with self.assertRaises(FileExistsError):j.write(f,[])
            with patch.object(j,'frozen',return_value='toy'),patch.object(j,'RUN',j.Path(p)):
                with self.assertRaises(FileNotFoundError):j.score()
if __name__=='__main__':unittest.main()
