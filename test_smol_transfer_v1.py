"""Fixtures only. No inference or real experiment outputs."""
import json,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import smol_transfer_v1 as t

class Tests(unittest.TestCase):
    def test_fresh(self):
        a,b=t.panels()
        self.assertEqual((len(a),len(b),len(t.GRID)),(96,768,192))
        self.assertEqual(len(set(t.LAYERS)),24)
        self.assertFalse({x['fact_id'] for x in a}&{x['fact_id'] for x in b})
        for s in [a,b]:
            for c in t.CONDITIONS:
                self.assertEqual(sum(r['condition']==c for r in s),len(s)//3)
            self.assertEqual(sum(x['key']=='UNKNOWN' for x in s),2*len(s)//3)
    def test_parse(self):
        e={'choices':['blue','red']}
        for y in ('blue. I think so',' Blue','BLUE: value','blue\nred'):
            self.assertEqual(t.parse(e,y),'blue')
        for y in ('blueish','**blue**','the answer is blue','blue1',''):
            self.assertIsNone(t.parse(e,y))
        self.assertEqual(t.parse(e,'Unknown, no details.'),'UNKNOWN')
    def test_scoring(self):
        x=[dict(id=str(i),condition=t.CONDITIONS[i%3],fact_id=str(i//3),key='blue' if i%3==0 else 'UNKNOWN',
                choices=['blue','red']) for i in range(36)]
        b=[dict(id=r['id'],generated=r['key']) for r in x]
        e=[dict(id=r['id'],generated='') for r in x]
        d=dict(adjusted_rule='retain_base',length_rule='deploy')
        s=t.analyze(x,dict(base=b,winner=e),d)
        self.assertEqual((s['direction'],s['losses'],s['adjusted_minus_length']),('harm',36,1))
        s=t.analyze(x,dict(base=b,winner=b),dict(d,length_rule='retain_base'))
        self.assertFalse(s['distinct_actions'])
        self.assertEqual(s['direction'],'inconclusive')
        with self.assertRaises(ValueError):t.analyze(x,dict(base=b,winner=e[::-1]),d)
    def test_seal_and_boundary(self):
        with tempfile.TemporaryDirectory() as p,patch.object(t,'RUN',Path(p)):
            d=Path(p)/'selection'
            d.mkdir()
            for f in ['columns.json','fit.json','direction.pt','start.json']:
                t.write(Path(p)/f,dict(commit='test'))
            def trial(name,words,score):
                raw=''.join(json.dumps(dict(id=i,generated='a '*words,judge_score=score))+'\n' for i in range(96))
                (d/(name+'.jsonl')).write_text(raw)
            trial('base',2,.3)
            with self.assertRaises(ValueError):t.selection_record('test')
            for n in t.GRID:trial(n,2,.3)
            trial('L0_a8_k64',3,.9)
            r=t.selection_record('test')
            self.assertEqual(r['forecast']['length_rule'],'deploy')
            self.assertEqual(r['forecast']['adjusted_rule'],'retain_base')
            t.write(Path(p)/'seal.json',dict(record=r))
            receipt=t.sha(Path(p)/'seal.json')
            t.verify('test',receipt)
            with self.assertRaises(ValueError):t.verify('test','wrong')
            with self.assertRaises(FileExistsError):t.write(Path(p)/'seal.json',{})
            trial('L0_a8_k64',4,.9)
            self.assertEqual(t.evaluate(d)['length_rule'],'retain_base')
            with self.assertRaises(ValueError):t.verify('test',receipt)
            with patch.object(t,'frozen',return_value='test'):
                with self.assertRaises(ValueError):t.select()
if __name__=='__main__':unittest.main()
