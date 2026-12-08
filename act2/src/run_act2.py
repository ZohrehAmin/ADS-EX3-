#!/usr/bin/env python3
"""Reproducible Act II balls-into-bins and two-choice chaining experiments."""
import argparse, json, os, time
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
SEED=20260217

def place(n,m,d,rng,mode='min',rho=0.0):
    loads=np.zeros(m,dtype=np.int32)
    # rho=1 identical choices; intermediate correlation uses a shared choice
    # with probability rho and independent second choice otherwise.
    for _ in range(n):
        a=int(rng.integers(m))
        if d==1: loads[a]+=1; continue
        if rho and d==2:
            b=a if rng.random()<rho else int(rng.integers(m)); choices=[a,b]
        else: choices=[a]+[int(rng.integers(m)) for _ in range(d-1)]
        if mode=='min': loads[min(choices,key=lambda j: loads[j])]+=1
        elif mode=='random': loads[choices[int(rng.integers(len(choices)))]]+=1
        else: loads[a]+=1
    return loads

def table_experiment(n,m,rng,mode):
    # Build two-choice chaining table, then query inserted keys and absent keys.
    buckets=[[] for _ in range(m)]; chosen=[]
    for k in range(n):
        a=int(rng.integers(m)); b=int(rng.integers(m))
        if mode=='min': q=a if len(buckets[a])<=len(buckets[b]) else b
        elif mode=='random': q=a if rng.integers(2)==0 else b
        else: q=a
        buckets[q].append(k); chosen.append((a,b,q))
    maxchain=max(map(len,buckets)); successful=[]
    for k,(a,b,q) in enumerate(chosen):
        # Search candidate chains in fixed order; count entries examined.
        count=len(buckets[a]) if q==a else 0
        if q==a: count=buckets[a].index(k)+1
        else:
            count=len(buckets[a])+buckets[b].index(k)+1
        successful.append(count+2) # two hash evaluations
    misses=[]
    for _ in range(max(1000,n//5)):
        a=int(rng.integers(m)); b=int(rng.integers(m))
        misses.append(len(buckets[a])+ (0 if a==b else len(buckets[b]))+2)
    return {'max_chain':maxchain,'mean_success_search_probes':float(np.mean(successful)),
            'p95_success_search_probes':float(np.percentile(successful,95)),
            'mean_miss_search_probes':float(np.mean(misses)),
            'mean_chain_load':n/m}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--out',default=os.path.join(os.path.dirname(__file__),'..')); args=ap.parse_args()
    out=os.path.abspath(args.out); os.makedirs(out+'/results',exist_ok=True); os.makedirs(out+'/figures',exist_ok=True)
    rng=np.random.default_rng(SEED); rows=[]
    m=1000
    for alpha in np.arange(.5,2.01,.1):
        n=int(round(alpha*m))
        for d,label,mode,rho in [(1,'d=1','min',0),(2,'d=2 min','min',0),(3,'d=3 min','min',0),(4,'d=4 min','min',0),
                                  (2,'d=2 random','random',0),(2,'correlated rho=.9','min',.9),(2,'identical choices','min',1)]:
            x=place(n,m,d,rng,mode,rho)
            rows.append({'alpha':round(n/m,3),'n':n,'m':m,'condition':label,'max_load':int(x.max()),'mean_load':float(x.mean()),'variance_load':float(x.var()),'empty_fraction':float(np.mean(x==0))})
    # Multi-run maxima for noisier tails, with 25 independent trials per key point.
    summary=[]
    for alpha in [.5,.75,1.,1.25,1.5,2.]:
        n=int(alpha*m)
        for d in [1,2,3,4]:
            mx=[int(place(n,m,d,rng).max()) for _ in range(25)]
            summary.append({'alpha':alpha,'d':d,'mean_max_load':float(np.mean(mx)),'sd_max_load':float(np.std(mx,ddof=1))})
    # table costs across load levels
    costs=[]
    for alpha in [.5,.75,1.,1.25,1.5,2.]:
        n=int(alpha*m)
        for mode in ['one','random','min']:
            costs.append({'alpha':alpha,'policy':mode,**table_experiment(n,m,rng,mode)})
    # Figures
    fig,ax=plt.subplots(figsize=(8,5))
    for d in [1,2,3,4]:
        z=[r for r in summary if r['d']==d]; ax.errorbar([r['alpha'] for r in z],[r['mean_max_load'] for r in z],yerr=[r['sd_max_load'] for r in z],marker='o',capsize=3,label=f'd={d}')
    ax.set(xlabel='Load factor α = n/m',ylabel='Maximum bin load',title='Balls into bins: effect of d choices'); ax.grid(alpha=.25); ax.legend(); fig.tight_layout(); fig.savefig(out+'/figures/f3_d_choices_balls_bins.png',dpi=180); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,5))
    for policy in ['one','random','min']:
        z=[r for r in costs if r['policy']==policy]; ax.plot([r['alpha'] for r in z],[r['mean_success_search_probes'] for r in z],marker='o',label=policy)
    ax.set(xlabel='Load factor α = n/m',ylabel='Mean probes per successful lookup (including 2 hash evaluations)',title='Lookup cost and the overhead of a second choice'); ax.grid(alpha=.25); ax.legend(title='Placement policy'); fig.tight_layout(); fig.savefig(out+'/figures/f3_overhead_vs_alpha.png',dpi=180); plt.close(fig)
    data={'seed':SEED,'settings':{'m':m,'alpha_grid':[round(x,1) for x in np.arange(.5,2.01,.1)],'tail_trials':25,'cost_query_policy':'search candidate chains in order; 2 hash evaluations counted'},'load_experiments':rows,'max_load_summary':summary,'two_choice_table_costs':costs}
    with open(out+'/results/act2_metrics.json','w') as f: json.dump(data,f,indent=2)
    # Report with highlights based on sampled data
    def pick(a,p): return next(x for x in costs if x['alpha']==a and x['policy']==p)
    random_vs_min=pick(1.,'random'); min1=pick(1.,'one'); min2=pick(1.,'min')
    corr={}
    for cond in ['d=2 min','correlated rho=.9','identical choices']:
        z=[r for r in rows if r['alpha']==1.0 and r['condition']==cond][0]; corr[cond]=z['max_load']
    lines=['# Act II — reproducible metrics report','',f'- Seed: `{SEED}`; generator: NumPy PCG64.','- Setup: m=1000 bins; load factor α from 0.5 through 2.0 in 0.1 increments; 25 replications for maximum-load summary.','- Search-probe accounting: inspect candidate chains in a fixed order; each lookup adds two hash evaluations.','', '## F3a — correlated choices','',f'At α=1.0, observed maximum loads: independent d=2: {corr["d=2 min"]}; ρ=0.9: {corr["correlated rho=.9"]}; identical choices: {corr["identical choices"]}. Correlation erodes the benefit because the second candidate supplies less independent placement information. The identical-choice case behaves like one choice.','', '## F3b — random choice versus least-loaded choice','',f'At α=1.0, mean maximum load across 25 runs is reported in the JSON/figure. For chaining lookup at α=1, mean successful lookup probe counts (including hash evaluations) were: one-choice {min1["mean_success_search_probes"]:.3f}; two candidates, random destination {random_vs_min["mean_success_search_probes"]:.3f}; least-loaded of two {min2["mean_success_search_probes"]:.3f}. Random destination can use randomization to spread keys, but does not exploit load information; the minimum rule does.','', '## F3c — cost of the second choice','',f'At α=1, the least-loaded two-choice policy uses {min2["mean_success_search_probes"]:.3f} mean successful-search probes versus {min1["mean_success_search_probes"]:.3f} for one-choice under this implementation. This accounting includes the two candidate hash evaluations; it excludes hardware cache misses and wall-clock calibration. At low load, where chains are mostly empty/short, the extra hash computation and candidate memory access may cost more in real time than the saved chain scan.','', '## Figures','', '- `../figures/f3_d_choices_balls_bins.png`: maximum load by d with standard-deviation error bars across 25 trials.','- `../figures/f3_overhead_vs_alpha.png`: successful search probe costs across α and placement policy.','', '## Reproduction','', 'Run `python act2/src/run_act2.py` from the project root. Outputs are deterministic for the fixed seed and NumPy generator. Full metrics are in `act2/results/act2_metrics.json`.','']
    report_md = out+'/results/act2_metrics_report.md'
    with open(report_md,'w',encoding='utf-8') as f: f.write('\n'.join(lines))
    # The Word report is optional; all primary outputs above are independent of python-docx.
    try:
        from docx import Document
        from docx.shared import Inches
    except ImportError:
        Document = None

    docx_report = None
    if Document is not None:
        doc = Document()
        for line in lines:
            if not line.strip():
                continue
            if line.startswith('# '): doc.add_heading(line[2:], level=0)
            elif line.startswith('## '): doc.add_heading(line[3:], level=1)
            elif line.startswith('- '): doc.add_paragraph(line[2:].replace('`',''), style='List Bullet')
            else: doc.add_paragraph(line.replace('`',''))
        doc.add_heading('Figures', level=1)
        for filename in ['f3_d_choices_balls_bins.png','f3_overhead_vs_alpha.png']:
            doc.add_picture(out+'/figures/'+filename, width=Inches(6.2))
            doc.add_paragraph(filename)
        docx_report = out+'/results/act2_metrics_report.docx'
        doc.save(docx_report)
        print('generated', report_md, docx_report, 'figures and metrics; rows=',len(rows),'costs=',len(costs))
    else:
        print('python-docx is not installed; skipped optional DOCX report. Markdown, JSON, and figures were generated.')
        print('generated', report_md, 'figures and metrics; rows=',len(rows),'costs=',len(costs))
if __name__=='__main__': main()
