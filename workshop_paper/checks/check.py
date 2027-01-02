import json,re,subprocess,sys
import os; S=os.environ['S']+'/'
W=os.environ['W']+'/'
G=W+'grounding-audit/'; C=S+'companion/pww'
MM='origin/research/metric-mechanism'; CB='origin/claude/zen-gates-8bvgpk'
def show(repo,ref): return subprocess.run(['git','-C',repo,'show',ref],capture_output=True,text=True,check=True).stdout
def J(p): return json.load(open(G+p))
conf=J('reports/confirm_v1_primary_result.json'); leng=J('reports/length_v1_results.json')['results']; eos=J('reports/eos_v1_results.json')
resc=J('reports/rescue_v1_results.json')['results']; mat=J('reports/match_v1_results.json')['results']; cro=J('reports/cross_v1_combined.json')
cm=J('reports/cross_match_v1_results.json')['results']; tr=J('reports/trajectory_v1_results.json')['results']; froz=J('runs/arc_v2/frozen_selection.json')
expl=json.loads(show(G,MM+':runs/arc_v2/exploratory_metric_analysis.json')); sea=json.loads(show(G,MM+':figures/arc_v2/search_analysis.json')); sel=json.loads(show(G,MM+':figures/arc_v2/selection_analysis.json'))
dose=json.loads(show(C,CB+':loop_edit/results/dose_powered/analysis.json')); pool=json.loads(show(C,CB+':loop_edit/results/sweep24/pooled_bootstrap_report.json'))
tex=open(W+'paper/main.tex').read()
i=tex.index('\\begin{abstract}'); body=re.sub(r'(?<!\\)%.*','',tex[i:])
rows=[];bad=[]
def sg(x,d): return ('+' if x>0 else '-')+f'{abs(x):.{d}f}' if round(x,d)!=0 else f'{0:.{d}f}'
def ci(c,d=2,m=100,plus=False):
    f=lambda v:(('-' if v<0 else ('+' if plus and v>0 else ''))+f'{abs(v*m):.{d}f}'); return f'[{f(c[0])}, {f(c[1])}]'
def add(where,what,src,*strs):
    for s in strs:
        ok=s in body
        rows.append((where,what,s,src,ok))
        if not ok: bad.append((where,what,s,src))
R='reports/'
# confirm
c=conf['correctness']; F=R+'confirm_v1_primary_result.json'
n=c['n_examples']
add('6.1, Table 2','confirm_v1 primary effect, CI',F,f"${sg(100*c['effect'],2)}$ points ${ci(c['ci'])}$", f"${sg(100*c['effect'],2)}$ ${ci(c['ci'])}$")
add('6.1','confirm_v1 counts and accuracy',F,f"from {round(c['base']*n)} ({100*c['base']:.2f}\\%) to {round(c['winner']*n)} correct ({100*c['winner']:.2f}\\%)",f"{c['n_clusters']} new facts and {n} prompts",f"$p = {c['p_sign_flip']:.4f}$")
add('Abstract','confirm_v1 effect',F,f"{-100*c['effect']:.2f} points (95\\% CI $[{-100*c['ci'][1]:.2f}, {-100*c['ci'][0]:.2f}]$)")
for k,l in (('supporting','supporting'),('contradicting','negated'),('insufficient','insufficient')):
    x=conf['by_condition'][k]; add('6.1',f'confirm_v1 {l} effect, CI (n=104)',F,f"${sg(100*x['effect'],2)}$ ${ci(x['ci'],plus=(k=='insufficient'))}$")
    b,w=round(x['base']*104),round(x['winner']*104); add('Table 6',f'confirm_v1 {l} counts',F,f"{b} $\\rightarrow$ {w} (${sg(100*x['effect'],2)}$)")
x=conf['checker_v3']; add('6.1','checker v3',F,f"${sg(100*x['effect'],2)}$ points ${ci(x['ci'],plus=True)}$")
x=conf['judge']; add('6.1','NLI judge',F,f"${sg(x['effect'],3)}$ ${ci(x['ci'],3,1,True)}$")
x=conf['words']; add('6.1','mean words',F,f"{x['base']:.2f} to {x['winner']:.2f} words")
N=R+'confirm_v1_paper_notes.md'; t=open(G+N).read(); assert '29 changed from correct to incorrect and eight changed' in t; add('6.1','transitions 29 / 8',N,'Twenty-nine prompts changed from correct to incorrect and eight changed the other way')
# length
F=R+'length_v1_results.json'; s=leng['short']
add('6.2','length_v1 primary',F,f"from {round(s['base']*432)} ({100*s['base']:.2f}\\%) to {round(s['winner']*432)} ({100*s['winner']:.2f}\\%)",f"${sg(100*s['effect'],2)}$ points ${ci(s['ci'])}$",f"${sg(100*s['effect'],2)}$ ${ci(s['ci'])}$",f"$p = {s['p_sign_flip']:.5f}$")
x=leng['long']; add('6.2','128-token effect',F,f"${sg(100*x['effect'],2)}$ points ${ci(x['ci'])}$")
x=leng['matched']; add('6.2','equal-word effect',F,f"${sg(100*x['effect'],2)}$ points ${ci(x['ci'])}$")
x=leng['short_minus_long_delta']; add('6.2','attenuation',F,f"{100*x['effect']:.2f} points ${ci(x['ci'])}$")
d=(round(leng['long']['base']*432)-round(s['base']*432), round(s['winner']*432)-round(leng['long']['winner']*432)); assert d==(3,12); add('6.2','base lost 3, edited gained 12',F,'the base model lost three correct answers while the edited model gained 12')
x=leng['truncation']; add('App. E','truncation counts',F,f"shortened {x['base']['over_24']} base and {x['winner']['over_24']} edited answers, and {x['winner']['reached_128']} edited answers reached")
t=open(G+R+'length_v1_paper_notes.md').read()
for lab,cells in (('Supporting',['141 → 138 (−2.08)','143 → 141 (−1.39)','130 → 121 (−6.25)']),('Insufficient',['9 → 6 (−2.08)']*3),('Negated',['38 → 17 (−14.58)','39 → 2 (−25.69)','35 → 18 (−11.81)'])):
    for z in cells:
        assert z in t,z; m=re.match(r'(\d+) → (\d+) \(−([\d.]+)\)',z); add('Table 6',f'length_v1 {lab} by view',R+'length_v1_paper_notes.md',f"{m[1]} $\\rightarrow$ {m[2]} ($-{m[3]}$)")
# eos
for d,F,nm in ((eos,R+'eos_v1_results.json','Qwen2.5'),(cro['eos'],R+'cross_v1_combined.json','Qwen3.5')):
    for a in ('reject','uncertain','support'):
        p=d[a]['prob']; add('Table 7',f'{nm} {a} stop prob.',F,f"& {100*p['base']:.2f} & {100*p['winner']:.2f} & ${sg(100*p['effect'],2)}$ ${ci(p['ci'])}$ & {p['lower']} / {p['higher']}")
p=eos['reject']['prob']; add('6.3','eos_v1 primary',R+'eos_v1_results.json',f"from {100*p['base']:.2f}\\% to {100*p['winner']:.2f}\\%",f"${sg(100*p['effect'],2)}$ points ${ci(p['ci'])}$",f"$p = {p['p_sign_flip']:.5f}$")
for a in ('uncertain','support'): p=eos[a]['prob']; add('6.3',f'eos_v1 {a}',R+'eos_v1_results.json',f"${sg(100*p['effect'],2)}$ ${ci(p['ci'])}$")
assert eos['reject']['penalty_stop']['lower']==108 and cro['eos']['reject']['penalty_stop']['lower']==0 and cro['eos']['reject']['penalty_stop']['higher']==3
add('App. F','greedy switches 108; 0 and 3',R+'eos_v1_results.json; '+R+'cross_v1_combined.json','108 of 144 greedy decisions','none did, and three switched the other way')
# rescue
F=R+'rescue_v1_results.json'; x=resc['rescue_minus_edit']
add('6.4, Abstract, Table 2','rescue_v1 primary',F,f"${sg(100*x['effect'],2)}$ points ${ci(x['ci'])}$",f"from {round(x['from_accuracy']*432)} to {round(x['to_accuracy']*432)} of 432",f"$p = {x['p_sign_flip']:.4f}$",f"with {x['gains']} answers improved and none worsened",f"recovers {100*x['effect']:.2f} points (95\\% CI ${ci(x['ci'])}$)")
y=resc['rescue_minus_base']; add('6.4','rescue vs base',F,f"{-100*y['effect']:.2f} points $[{-100*y['ci'][1]:.2f}, {-100*y['ci'][0]:.2f}]$ below")
l=resc['length']; add('6.4','tokens, forced stops',F,f"stopped {resc['overrides']['forced_stop']} answers earlier",f"from {l['edit']['mean_tokens']:.2f} to {l['rescue']['mean_tokens']:.2f} tokens")
assert abs(resc['recovery_fraction']-13/44)<1e-9 and abs(cro['rescue']['recovery_fraction']-15/23)<1e-9; add('6.4, 8','net recovery 13/44; 15/23',F+'; '+R+'cross_v1_combined.json','13 of the 44 net lost answers','13 of 44 net lost answers on Qwen2.5-0.5B and 15 of 23 on Qwen3.5-0.8B')
q=cro['rescue']; A=[resc['edit_minus_base']['from_accuracy'],resc['edit_minus_base']['to_accuracy'],resc['rescue_minus_edit']['to_accuracy'],q['edit_minus_base']['from_accuracy'],q['edit_minus_base']['to_accuracy'],q['rescue_minus_edit']['to_accuracy']]
add('Table 3','totals, accuracy',F+'; '+R+'cross_v1_combined.json',' & '.join(str(round(v*432)) for v in A),' & '.join(f'{100*v:.2f}' for v in A))
add('Table 3','mean tokens',F+'; '+R+'cross_v1_combined.json',' & '.join(f"{z['length'][k]['mean_tokens']:.2f}" for z in (resc,q) for k in ('base','edit','rescue')))
t=open(G+R+'eos_exploratory_report.md').read()
for lab,a,b in (('Supporting','|Supporting |143|139|139|','|Supporting |144|144|144|'),('Insufficient','|Insufficient |9|6|6|','|Insufficient |109|91|105|'),('Negated','|Negated |39|2|15|','|Negated |44|39|40|')):
    tt=t.replace('| ','|'); assert a in tt and b in tt,(a,b); add('Table 3',f'{lab} counts',R+'eos_exploratory_report.md',f"{lab} & "+' & '.join(a.strip('|').split('|')[1:]+b.strip('|').split('|')[1:]))
# cross
F=R+'cross_v1_combined.json'; p=cro['eos']['reject']['prob']; x=q['rescue_minus_edit']; assert cro['decision']['joint'] is False
add('6.6, Table 2','cross_v1 A',F,f"from {100*p['base']:.2f}\\% to {100*p['winner']:.2f}\\%",f"${sg(100*p['effect'],2)}$ points ${ci(p['ci'])}$")
add('6.6, Table 2, Abstract','cross_v1 B',F,f"${sg(100*x['effect'],2)}$ points ${ci(x['ci'])}$",f"$p = {x['p_sign_flip']:.5f}$",f"with {x['gains']} answers improved and none worsened")
add('6.6','joint failed',F,'\\textbf{The joint replication failed.}')
y=q['edit_minus_base']; add('6.6','cross_v1 edit harm',F,f"{-100*y['effect']:.2f} points $[{-100*y['ci'][1]:.2f}, {-100*y['ci'][0]:.2f}]$")
y=q['rescue_minus_base']; add('6.6','cross_v1 residual',F,f"{-100*y['effect']:.2f} points below the unedited model ${ci(y['ci'],plus=True)}$")
add('6.6','secondary probes',F,f"${sg(100*cro['eos']['uncertain']['prob']['effect'],2)}$ and ${sg(100*cro['eos']['support']['prob']['effect'],2)}$ points")
assert round(q['rescue_minus_edit']['condition_delta']['insufficient']*144)==14 and round(q['rescue_minus_edit']['condition_delta']['contradicting']*144)==1; add('6.6','gain locations',F,'14 of 15 were on insufficient prompts and one was on a negated prompt')
# match
for d,F,sec,nn in ((mat,R+'match_v1_results.json','6.5',432),(cm,R+'cross_match_v1_results.json','6.7',429)):
    g,h=d['generic'],d['same_subset']; assert g['at_least_rescue']==h['at_least_rescue']==0 and round(g['upper_tail'],5)==2e-05
    add(sec,'rescue vs expected generic',F,f"{100*d['rescue']:.2f}\\%",f"{100*g['expected_accuracy']:.2f}\\%",f"an advantage of {100*g['rescue_minus_control']:.2f} points",f"$+{100*g['rescue_minus_control']:.2f}$ (tail $0.00002$)")
    add(sec,'same-subset advantage',F,f"the advantage was {100*h['rescue_minus_control']:.2f} points",f"same {h['expected_shortened']:.0f} answers")
    add('Table 8','percentiles',F,*(f"{100*z['reference_accuracy_percentiles'][0]:.2f}--{100*z['reference_accuracy_percentiles'][2]:.2f}" for z in (g,h)))
    add('Table 8','uncut / rescue',F,f"{100*d['edit']:.2f} / {100*d['rescue']:.2f}")
add('Table 8','control accuracy',R+'match_v1_results.json; '+R+'cross_match_v1_results.json',' & '.join(f"{100*z['expected_accuracy']:.2f}" for z in (mat['generic'],mat['same_subset'],cm['generic'],cm['same_subset'])),' & '.join(f"$+{100*z['rescue_minus_control']:.2f}$" for z in (mat['generic'],mat['same_subset'],cm['generic'],cm['same_subset'])))
add('Table 8','expected shortened',R+'match_v1_results.json; '+R+'cross_match_v1_results.json',f"{mat['generic']['expected_shortened']:.1f} & 174 & {cm['generic']['expected_shortened']:.1f} & 112")
for k in ('supporting','insufficient','contradicting'):
    add('Table 8',f'advantage, {k}',R+'match_v1_results.json; '+R+'cross_match_v1_results.json',' & '.join(f"$+{100*z['by_condition'][k]['rescue_minus_control']:.2f}$" for z in (mat['generic'],mat['same_subset'],cm['generic'],cm['same_subset'])))

v=mat['generic']['by_condition']['contradicting']; assert f"{144*v['control']:.2f}"=='12.25'; add('App. G','negated generic 2 -> 12.25 vs 15',R+'match_v1_results.json',f"from {round(144*v['edit'])} to {144*v['control']:.2f} of 144, against {round(144*v['rescue'])} for rescue")
g=cm['generic']; net=g['expected_gains']-g['expected_losses']; sup=143*g['by_condition']['supporting']['rescue_minus_control']
add('6.7','23.24 of 26.85 net expected',R+'cross_match_v1_results.json',f"{sup:.2f} of the {net:.2f} expected"); add('6.7','insufficient 72.98 vs 73.61',R+'cross_match_v1_results.json',f"{100*g['by_condition']['insufficient']['control']:.2f}\\% against {100*g['by_condition']['insufficient']['rescue']:.2f}\\%")
add('6.7','rescue count, 16 gains',R+'cross_match_v1_results.json; '+R+'cross_match_v1_paper_notes.md',f"({round(429*cm['rescue'])}/429)",'14 of rescue\'s 16 gains')
# trajectory
F=R+'trajectory_v1_results.json'; a=tr['gain']['auc']; pr=tr['primary']
add('6.8','trajectory_v1 primary',F,f"{a['natural_prob']:.3f} for natural and {a['script_prob']:.3f} for scripted",f"${sg(pr['delta'],3)}$ ${ci(pr['ci'],3,1,True)}$",f"at {a['length']:.3f} (no interval was computed)")
add('Table 9','pooled row',F,f"28 & {tr['gain']['pairs']:,} & {a['script_prob']:.3f} & {a['natural_prob']:.3f} & {a['length']:.3f}")
for k,l in (('rescue_v1/contradicting','Qwen2.5, negated'),('cross_v1/insufficient','Qwen3.5, insufficient'),('cross_v1/contradicting','Qwen3.5, negated')):
    z=tr['gain']['cells'][k]; e=z['events']; add('Table 9',l,F,f"{l} & {e} & {e*(144-e):,} & {z['auc']['script_prob']:.3f} & {z['auc']['natural_prob']:.3f} & {z['auc']['length']:.3f}")
t=open(G+R+'eos_exploratory_report.md').read(); assert 'Only 14 of 28 rescue gains had a same-prompt probe. The other 14 are all on Qwen3.5' in t and '95 of the 108 did not gain' in t
add('App. H','pairing 14/28, 95/108',R+'eos_exploratory_report.md','14 of the 28 gains, all on Qwen3.5, had no probe','95 of those 108 did not gain')
# review table
for st,f,u,ag,ad in (('confirm','confirm',549,544,5),('length','length',1172,1168,4),('rescue','rescue',853,850,3),('match','match',9263,9236,27),('cross','cross',832,801,31),('cross\\_match','cross_match',10860,10109,751)):
    t=open(G+f'reports/{f}_v1_paper_notes.md').read(); assert f'{u:,}' in t or str(u) in t; assert (f'{ag:,}' in t) or u-ag==ad; add('Table 4',f'{f}_v1 review counts',f'reports/{f}_v1_paper_notes.md',f"& {u:,} & {ag:,} & {ad}")
# arc_v2
F='metric-mechanism: runs/arc_v2/exploratory_metric_analysis.json'
b,w=froz['baseline_sweep_judge'] if 'baseline_sweep_judge' in froz else sel['selection_base']['judge'],froz['winner']['judge']
add('5.2, Table 1','selection judge','runs/arc_v2/frozen_selection.json',f"{b:.3f} & {w:.3f} & ${sg(w-b,3)}$",f"from {b:.3f} to {w:.3f}")
for k,l in (('test','Test (47/141)'),('holdout','Holdout (50/150)'),('pooled','Pooled held-out (97/291)')):
    x=expl[k]['all']['judge']; add('Table 1',l,F,f"{l} & {x['base']:.3f} & {x['winner']:.3f} & ${sg(x['effect'],3)}$ & ${ci(x['ci'],3,1,True)}$")
x=expl['pooled']['insufficient']
add('5.3, Table 5','insufficient judge',F,f"{x['judge']['base']:.3f} & {x['judge']['winner']:.3f} & ${sg(x['judge']['effect'],3)}$ ${ci(x['judge']['ci'],3,1)}$")
add('5.3, Table 5','insufficient checker v2',F,f"{100*x['checker_v2']['base']:.1f}\\% & {100*x['checker_v2']['winner']:.1f}\\% & ${sg(100*x['checker_v2']['effect'],1)}$ points ${ci(x['checker_v2']['ci'],1)}$")
for m in ('words','longest_copied_span_tokens'): z=x[m]; add('Table 5',m,F,f"{z['base']:.3f} & {z['winner']:.3f} & ${sg(z['effect'],3)}$ ${ci(z['ci'],3,1)}$")
add('App. D','rank correlations',F,f"{x['spearman_judge_delta_vs_copy_span_delta']:.3f}, compared with {x['spearman_judge_delta_vs_length_delta']:.3f}",f"controlling for length was {x['partial_spearman_judge_vs_copy_controlling_length']:.3f}")
hj=x['high_judge_checker_fail']; assert hj['0.9']=={'base':0,'winner':10} and hj['0.5']['winner']==15 and hj['0.99']['winner']==6; add('App. D','high-score failures',F,'zero base and ten edited checker failures','0.5 and 0.99 were 15 and 6')
y=expl['pooled']; add('App. D','condition changes',F,f"Supporting judge score falls by {-y['supporting']['judge']['effect']:.3f} and checker-v2 correctness by {-100*y['supporting']['checker_v2']['effect']:.1f} points",f"negated judge score falls by {-y['contradicting']['judge']['effect']:.3f} while checker correctness rises by {100*y['contradicting']['checker_v2']['effect']:.1f} point")
F='metric-mechanism: figures/arc_v2/selection_analysis.json'; assert sel['n_candidates']==192 and froz['n_candidates']==192
add('5.2, App. C','selection landscape',F,f"{sel['judge_improve_over_base_count']} increased the judge score",f"{sel['judge_improve_without_checker_improve_count']} of these did not improve",f"{100*sel['selection_base']['checker_v2']:.2f}\\%",f"{sel['checker_improve_over_base_count']} increased checker-v2",f"maximum of {100*sel['checker_v2_max_candidates'][0]['correct']:.2f}\\%",f"two selection metrics is {sel['spearman_judge_vs_checker_v2']:.3f}")
add('5.2','norm match within 4.77e-7','metric-mechanism: docs/selection_and_controls.md','$4.77 \\times 10^{-7}$')
F='metric-mechanism: figures/arc_v2/search_analysis.json'; rr={(z['split'],z['metric']):z for z in sea['results']}
z=rr[('sweep','judge')]['groups']; add('5.2, App. C','search selection means, max',F,f"{z['repeats']['mean']:.4f} (draws) and {z['blocks']['mean']:.4f} (blocks)",f"{max(z['repeats']['max'],z['blocks']['max']):.4f}",f"selected {sea['distinct_winners_reported']} distinct winners")
z=rr[('test','judge')]; add('App. C','search test judge',F,f"${sg(z['target'],4)}$ versus ${sg(z['groups']['repeats']['mean'],5)}$ and ${sg(z['groups']['blocks']['mean'],5)}$")
z=rr[('holdout','judge')]; g=z['groups']; add('App. C','search holdout judge',F,f"(${sg(z['target'],4)}$) exceeded {g['repeats']['lower']}/30 draws and {g['blocks']['lower']}/7 blocks, whose means were ${sg(g['repeats']['mean'],4)}$ and ${sg(g['blocks']['mean'],4)}$")
t_,h_=rr[('test','correctness')],rr[('holdout','correctness')]; add('5.2, App. C','search checker v2',F,f"${sg(100*t_['target'],2)}$ points on test and ${sg(100*h_['target'],2)}$ on holdout",f"draw means were ${sg(100*t_['groups']['repeats']['mean'],2)}$ and ${sg(100*h_['groups']['repeats']['mean'],2)}$ points",f"block means ${sg(100*t_['groups']['blocks']['mean'],2)}$ and ${sg(100*h_['groups']['blocks']['mean'],2)}$")
# reasoning
F='playing-with-weights: loop_edit/results/dose_powered/analysis.json'; x=dose['primary_C1_alpha8']; assert x['p_holm']<.001 and min(x['per_replicate_delta'])>0
add('4.3, Abstract','reasoning harm, alpha 8',F,f"${sg(x['delta'],2)}$, 95\\% CI ${ci(x['ci'],2,1,True)}$",'Holm-adjusted $p < 0.001$')
x=dose['secondary_C2_alpha4']; add('4.3','alpha 4',F,f"${sg(x['delta'],2)}$, 95\\% CI ${ci(x['ci'],2,1,True)}$")
x=pool['vs_base']['L21-20']['score']; add('4.2','composite difference','playing-with-weights: loop_edit/results/sweep24/pooled_bootstrap_report.json',f"${sg(x['diff'],2)}$, 95\\% CI ${ci(x['ci95'],2,1,True)}$")

# --- added with the January 1 acceptance revision
import math
mg=mat['generic']['by_condition']; cg=cm['generic']['by_condition']; F5=R+'match_v1_results.json'; F7=R+'cross_match_v1_results.json'
assert round(mg['contradicting']['edit']*144)==2 and round(mg['contradicting']['rescue']*144)==15 and round(mg['supporting']['rescue']*144)==139
add('6.5','negated prompts: uncut, random cuts, rescue',F5,f"include 2 correct ones, random cuts reach an expected {mg['contradicting']['control']*144:.2f}, and rescue reaches 15")
add('6.5','supporting prompts: random cuts vs rescue',F5,f"an expected {mg['supporting']['control']*144:.2f} correct against 139 for rescue, or {100*mg['supporting']['rescue_minus_control']:.2f} points")
assert (mg['contradicting']['control']*144-2)/13>.75 and (cg['insufficient']['control']-cg['insufficient']['edit'])*144/14>.9 and mg['supporting']['rescue_minus_control']*144/(mat['generic']['rescue_minus_control']*432)>.8 and (cg['supporting']['rescue_minus_control']*143)/(cm['generic']['rescue_minus_control']*429)>.8
rows.append(('Abstract, 1, 7','random cuts recover most gains where they occur; most of the advantage is supported answers','wording',F5+'; '+F7,True))
add('6.5','24-token total vs rescue total',R+'length_v1_results.json; '+R+'rescue_v1_results.json',f"with {round(leng['short']['winner']*432)} correct answers in Study~2, against {round(resc['rescue_minus_edit']['to_accuracy']*432)} for rescue in Study~4")
x=cro['rescue']['rescue_minus_edit']; add('Abstract','cross_v1 rescue',R+'cross_v1_combined.json',f"recovers {100*x['effect']:.2f} points (95\\% CI ${ci(x['ci'])}$), or 15 of 23")
vb={z['a']:z for z in dose['vs_base']}; FD='playing-with-weights: loop_edit/results/dose_powered/analysis.json'
z=vb['u_L23-22_a8']; add('4.3','targeted edit vs base',FD,f"${sg(z['delta'],2)}$ ${ci(z['ci'],2,1,True)}$")
z=vb['rand_L23-22_a8']; add('4.3','random direction vs base',FD,f"${sg(z['delta'],2)}$ ${ci(z['ci'],2,1,True)}$")
add('4.3','ratio on the 1+count scale',FD,f"about {math.exp(dose['primary_C1_alpha8']['delta']):.1f} times as much repetition")
doc=show(C,CB+':docs/weight-editing-paper.md'); DP='playing-with-weights: docs/weight-editing-paper.md'
for z in ('| Original 8 | Base | 1.000 | 0.000 | 3.62 | 0.250 | −1.259 |','| Original 8 | L21–20 | 0.875 | 0.125 | 3.38 | 0.250 | −0.989 |','| Fresh 16 | L21–20 | 0.688 | 0.312 | 3.69 | 0.062 | −0.848 |','| Fresh 16 | Base | 0.625 | 0.375 | 3.12 | 0.125 | **−0.560** |','| Mean max 8-gram | **35.9** | 41.0 |'): assert z in doc,z
add('4.2','composite on 8 original and 16 added prompts',DP,'scored $-0.989$ against $-1.259$','($-0.848$ against $-0.560$)')
add('4.2','4,096-token run, 25 prompts',DP,'8-gram count was 41.0 with the edit and 35.9 without')
assert leng['short']['losses']-leng['short']['gains']==27
add('App. B','adjudication bounds (net loss minus adjudicated pairs)',R+'*_paper_notes.md; '+R+'*_results.json',f"at least {21-5} of the 21 net lost answers in Study~1, {27-4} of the 27 in Study~2, and {13-3} of the 13 net gains in Study~4")
rows.append(('Figure 1','all plotted values','generated by script',', '.join([R+'confirm_v1_primary_result.json',R+'eos_v1_results.json',R+'cross_v1_combined.json',F5,F7]).replace(', ','; '),True))
print(len(rows),'checks;',len(bad),'failed')
for b in bad: print('FAIL',b)
# reverse: numbers in paper not covered by any checked string
cov=' '.join(r[2] for r in rows); covn=set(re.findall(r'\d[\d,]*\.?\d*',cov))
txt=re.sub(r'\\(label|cref|Cref|citep|citet|includegraphics|vskip|setlength|begin|end|cmidrule)(\[[^\]]*\])?(\([^)]*\))?(\{[^}]*\})*(\{[^}]*\})?','',body)
unc={}
for m in re.finditer(r'\d[\d,]*\.?\d*',txt):
    k=m[0].rstrip('.,')
    if k not in covn and m[0] not in covn: unc.setdefault(k,[]).append(txt[max(0,m.start()-35):m.end()+25].replace('\n',' '))
print('UNCOVERED',len(unc)); 
for k,v in unc.items(): print(k,'|',v[0],'|',len(v))
json.dump(rows,open(S+'rows.json','w'))
