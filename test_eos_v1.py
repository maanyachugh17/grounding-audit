import unittest
import torch
import eos_v1 as e
from transformers import Qwen2Config,Qwen2ForCausalLM

class Check(unittest.TestCase):
    def test_scores(self):
        m=e.metrics(torch.tensor([1.,1.05,0.]),[1,1],(1,2))
        self.assertEqual((m['raw_stop'],m['penalty_stop']),(1,0))
        self.assertAlmostEqual(m['prob'],m['end_turn']+m['end_text'])
        self.assertAlmostEqual(m['prob'],torch.tensor(m['log_odds']).sigmoid().item(),places=6)
        self.assertRaises(ValueError,e.metrics,torch.tensor([float('nan'),1,2]),[0],(1,2))

    def test_synthetic_forward(self):
        torch.manual_seed(0)
        model=Qwen2ForCausalLM(Qwen2Config(vocab_size=151646,hidden_size=8,intermediate_size=16,
              num_hidden_layers=1,num_attention_heads=2,num_key_value_heads=1)).eval()
        ids=[4,7,3]
        got=e.measure(model,[dict(ids=ids)],'cpu')[0]
        full=model(torch.tensor([ids]),use_cache=False).logits
        self.assertAlmostEqual(got['prob'],e.metrics(full[0,-1],ids)['prob'],places=8)

    def test_summary(self):
        rows=e.read(e.MANIFEST)
        self.assertEqual(len(rows),432)
        a=[dict(prob=.75,raw_stop=1)]*432
        b=[dict(prob=.25,raw_stop=0)]*432
        r=e.analyze(rows,a,b)['reject']
        self.assertEqual(r['prob']['ci'],[-.5,-.5])
        self.assertEqual(r['raw_stop']['lower'],144)
        self.assertRaises(ValueError,e.analyze,rows,a,b[:-1])

if __name__=='__main__':
    unittest.main()
