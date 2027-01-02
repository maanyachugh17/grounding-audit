"""PLAN_QUESTION.md. Same analysis as analyse.py, for our own judge given the question."""
import os,json; import analyse; S,H=os.environ['S'],os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(H+'/scores_question.json'): s=[z for k in range(4) for z in json.load(open(f'{S}/q_{k}.json'))]; assert len(s)==2493==len({(z['set'],z['row']) for z in s}); json.dump(s,open(H+'/scores_question.json','x'))
json.dump(analyse.main(json.load(open(H+'/scores_question.json'))),open(H+'/results_question.json','w'),indent=1)
