import smol_transfer_v3 as s
import unittest,tempfile
from pathlib import Path
from unittest.mock import patch

class Test(unittest.TestCase):
    def test_validation(self):
        v=s.validate()
        self.assertEqual(v,s.read(s.MAN)['validation'])
        self.assertEqual((v['pooled_rows'],v['forms'],v['errors'],v['challenge']['total']),(192,17,0,1168))
    def test_fresh(self):
        x=s.panel()
        self.assertEqual(s.V.digest(x),s.read(s.MAN)['panel'])
        self.assertEqual(len(x),768)
        self.assertFalse(s.occupied(x)&s.occupied(s.earlier()+sum(s.development(),[])))
        for obj,field,vals in s.V.DOMAINS:
            for v in vals.split():
                self.assertEqual(sum(r['field']==field and r['condition']=='support' and r['value']==v for r in x),16)
        self.assertTrue(all(r['value'] is None for r in x if r['condition']=='missing'))
    def test_lock(self):
        m=s.integrity()
        self.assertEqual(m['forecast']['winner'],'L26_a8_k32')
        with tempfile.TemporaryDirectory() as d,patch.object(s.T,'SRC',Path(d)):
            s.write(Path(d)/'seal.json',{})
            with self.assertRaises(ValueError):s.integrity()
            with patch.object(s,'RUN',Path(d)),patch.object(s,'frozen',return_value='mock'):
                with self.assertRaises(ValueError):s.run()
    def test_scoring(self):
        x=s.development()[0]
        a=[dict(id=r['id'],generated='irrelevant',ids=[1],end=2) for r in x]
        b=[dict(id=r['id'],generated=r['context'] if r['condition']!='missing' else 'unknown',ids=[1],end=2) for r in x]
        for u,v,d in [(a,b,'supports_both'),(b,a,'contradicts_both'),(a,a,'inconclusive')]:
            report,details=s.analyze(x,dict(base=u,winner=v))
            self.assertEqual(report['finding'],d)
            self.assertEqual(report['adjusted_minus_length'],0)
            self.assertEqual(len(details['base']),48)
        self.assertEqual(report['residual_reclassification_range'],[-1,1])
        with self.assertRaises(ValueError):s.analyze(x,dict(base=a,winner=b[:-1]))
        b[0]['end']=None
        with self.assertRaises(ValueError):s.analyze(x,dict(base=a,winner=b))
if __name__=='__main__':unittest.main()
