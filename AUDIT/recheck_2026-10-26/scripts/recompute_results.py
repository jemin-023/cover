"""Independent raw JSON/JSONL reductions, paired tests, and seed inventories.

Requires numpy and scipy (the audit's local _deps is searched automatically).
Imports no project analysis or training code. Writes only under AUDIT/.
"""
from pathlib import Path
import csv
import itertools
import json
import math
import sys
from collections import defaultdict

OUT=Path(__file__).resolve().parents[1]
ROOT=OUT/'source'
sys.path.insert(0,str(OUT.parent/'_deps'))
import numpy as np
from scipy import stats

OFFSETS={'confirm_c1':10,'confirm_c2':20,'confirm_c3_ckpt':50,
         'wp2_guard':40,'wp2_table':40,'wp2_table_M':40,'wp2_table_M2':40,
         'wp3_deepnet':20}
DATA={}
GROUPS={}

def clean(x):
    if isinstance(x,dict): return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple,np.ndarray)): return [clean(v) for v in x]
    if isinstance(x,(np.floating,float)): return float(x) if math.isfinite(x) else None
    if isinstance(x,np.integer): return int(x)
    if isinstance(x,np.bool_): return bool(x)
    return x

def dump(name,x):
    (OUT/name).write_text(json.dumps(clean(x),indent=2,allow_nan=False),encoding='utf-8')

def read_runs():
    for path in sorted((ROOT/'code/results').rglob('*')):
        if path.suffix=='.json':
            obj=json.loads(path.read_text(encoding='utf-8'))
            if not isinstance(obj,dict) or 'runs' not in obj: continue
            runs=obj['runs']
        elif path.suffix=='.jsonl' and 'tau_' not in path.name:
            runs=[json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        else: continue
        name=path.stem
        if name.startswith(('lm2','bench_cost','separability','xhw')): continue
        DATA[name]=runs
        groups=defaultdict(list)
        for r in runs:
            if 'arm' not in r:
                r['arm']='|'.join([r['method'],r['pi'],r['setup']])
            rr=dict(r)
            rr['actual_seed']=r['seed']+OFFSETS.get(name,0)
            if 'pc' in r:
                for k,v in enumerate(r['pc']): rr[f'pc{k}']=v
                rr['weak_pc']=float(np.mean(r['pc'][3:]))
            if 'pcx' in r:
                for k,v in enumerate(r['pcx']): rr[f'pcx{k}']=v
            # Tune files may contain multiple hyperparameter settings per seed.
            arm=rr['arm']
            if name.startswith('lm1t'): arm += '|hp='+str(rr['hp'])
            groups[(r['world'],arm)].append(rr)
        GROUPS[name]=groups

def vals(name,world,arm,key):
    rs=GROUPS[name][(world,arm)]
    result={r['actual_seed']:r[key] for r in rs if key in r and isinstance(r[key],(int,float)) and np.isfinite(r[key])}
    assert len(result)==sum(key in r and isinstance(r[key],(int,float)) and np.isfinite(r[key]) for r in rs), (name,world,arm,key)
    return result

def delta(name,world,a,b,key='xent'):
    av,bv=vals(name,world,a,key),vals(name,world,b,key)
    seeds=sorted(set(av)&set(bv))
    return seeds,np.array([av[s]-bv[s] for s in seeds])

def desc(d,better='less'):
    d=np.asarray(d,dtype=float)
    return {'n':len(d),'mean':np.mean(d),'sd_population':np.std(d),'sd_sample':np.std(d,ddof=1) if len(d)>1 else None,
            'median':np.median(d),'wins':np.sum(d<0) if better=='less' else np.sum(d>0),'min':np.min(d),'max':np.max(d)}

def tests(d,seeds,better='less'):
    d=np.asarray(d,dtype=float)
    x=d if better=='less' else -d
    n=len(x)
    t=stats.ttest_1samp(x,0,alternative='less')
    nonzero=x[x!=0]
    sign=stats.binomtest(int(np.sum(nonzero<0)),len(nonzero),0.5,alternative='greater') if len(nonzero) else None
    wil=stats.wilcoxon(x,alternative='less',method='auto') if np.any(x!=0) else None
    rng=np.random.default_rng(2501026)
    boot=np.mean(d[rng.integers(0,n,size=(30000,n))],axis=1)
    return dict(desc(d,better),seeds=seeds,differences=d,t_one_sided=t.pvalue,
                t_two_sided=stats.ttest_1samp(x,0).pvalue,
                sign_one_sided=sign.pvalue if sign else 1.0,
                sign_two_sided=stats.binomtest(int(np.sum(nonzero<0)),len(nonzero),0.5).pvalue if len(nonzero) else 1.0,
                wilcoxon_one_sided=wil.pvalue if wil else 1.0,
                bootstrap_percentile_95=np.quantile(boot,[.025,.975]))

def main():
    read_runs()
    summaries=[];pairs=[];inventory=[]
    for name,groups in GROUPS.items():
        for (world,arm),rs in groups.items():
            keys=sorted(set().union(*(r.keys() for r in rs))-{'seed','actual_seed','T','lr0','decay','secs'})
            inventory.append(dict(dataset=name,world=world,arm=arm,stored_seeds=sorted(r['seed'] for r in rs),actual_seeds=sorted(r['actual_seed'] for r in rs)))
            for key in keys:
                vs=[r[key] for r in rs if key in r and isinstance(r[key],(float,int)) and np.isfinite(r[key])]
                if not vs: continue
                summaries.append(dict(dataset=name,world=world,arm=arm,metric=key,**desc(vs)))
        for world in sorted({w for w,a in groups}):
            arms=sorted(a for w,a in groups if w==world)
            ref='FedNova' if 'FedNova' in arms else None
            if ref:
                for arm in arms:
                    if arm==ref: continue
                    for key in ['xent','worst','mixt','mean','c4','c4x','jitter','weak','weak_pc','acc','worst_acc']:
                        seeds,d=delta(name,world,arm,ref,key)
                        if not len(d): continue
                        better='less' if key in ['xent','c4x','jitter','weak'] or (name=='lm1e_w0' and key in ['worst','mixt','weak_pc']) else 'greater'
                        pairs.append(dict(dataset=name,world=world,arm=arm,reference=ref,metric=key,**desc(d,better),seeds=seeds,differences=d.tolist()))
    dump('recomputed_aggregates.json',summaries)
    dump('recomputed_pairs.json',pairs)
    dump('seed_inventory.json',inventory)
    for fn,rows in [('recomputed_aggregates.csv',summaries),('recomputed_pairs.csv',pairs)]:
        with (OUT/fn).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(clean(rows))

    headlines={}
    def add(tag,name,world,a,b,key='xent',better='less'):
        seeds,d=delta(name,world,a,b,key)
        headlines[tag]=tests(d,seeds,better)
    for world in ['S2','REV','O','L','S1']:
        add('C1_'+world,'confirm_c1',world,'FedNova+deep','FedNova')
        add('C2_'+world,'confirm_c2',world,'FedNova+deep','FedNova')
        add('WP2b_'+world,'wp2_table',world,'FINAL','FedNova')
        add('C3_'+world,'confirm_c3_ckpt',world,'deep-ckpt','FedNova')
    for a,b in [('FedNova+deep','FedNova'),('FedNova+deep','top-half'),('FedNova+deep','top-double'),('top-double','FedNova'),('full-same','FedNova+deep')]:
        ds=[]
        for world in ['S2','REV','O','L']:
            seeds,d=delta('confirm_c2',world,a,b)
            assert seeds==list(range(20,40))
            ds.append(d)
        headlines['C2_combined_'+a+'_minus_'+b]=tests(np.mean(ds,axis=0),seeds)
    for a,b in [('COVER','FedNova'),('COVER','top-same'),('top-same','FedNova')]:
        for key in ['xent','weak','worst','mixt']:
            add('LM1_'+a+'_minus_'+b+'_'+key,'lm1e_w0','X',a,b,key)
    seeds,lm=delta('lm1e_w0','X','COVER','FedNova')
    headlines['LM1_exploratory_without_seed66']=tests(lm[np.array(seeds)!=66],[s for s in seeds if s!=66])
    pv=np.array([v['t_one_sided'] for v in headlines.values()]);m=len(pv)
    order=np.argsort(pv);holm=np.maximum.accumulate((m-np.arange(m))*pv[order]);holm=np.minimum(1,holm)
    for i,idx in enumerate(order): list(headlines.values())[idx]['holm_selected_family']=holm[i]
    for v in headlines.values():
        v['bonferroni_100']=min(1,100*v['t_one_sided'])
        v['bonferroni_500']=min(1,500*v['t_one_sided'])
    dump('stats_output.json',headlines)

    # The dose experiment: recompute world means and regressions from raw arrays.
    tau=json.loads((ROOT/'code/results/wp3_tau.json').read_text())
    dose=[]
    for world in tau:
        seeds,d=delta('wp3_deepnet',world,'FedNova+deep','FedNova')
        _,wd=delta('wp3_deepnet',world,'FedNova+deep','FedNova','worst')
        low,top=map(float,world[1:].split('_'))
        dose.append(dict(world=world,dose_low=low,dose_top=top,gain=float(-np.mean(d)),gain_wins=int(np.sum(d<0)),
                         worst_diff=float(np.mean(wd)),worst_wins=int(np.sum(wd>0)),
                         tau_low_start=float(np.mean(tau[world]['start']['low'])),tau_low_end=float(np.mean(tau[world]['end']['low']))))
    ordinary=[r for r in dose if r['dose_top']==.15]
    exclude=[r for r in dose if r['world']!='W0_0.4']
    dose_stats={'worlds':dose,'spearman_dose_six':stats.spearmanr([r['dose_low'] for r in ordinary],[r['gain'] for r in ordinary]).statistic,
        'spearman_tau_all':stats.spearmanr([r['tau_low_end'] for r in dose],[r['gain'] for r in dose]).statistic,
        'spearman_tau_excluding_W0_0_4':stats.spearmanr([r['tau_low_end'] for r in exclude],[r['gain'] for r in exclude]).statistic,
        'fit_all_slope_intercept':np.polyfit([r['tau_low_end'] for r in dose],[r['gain'] for r in dose],1),
        'fit_excluding_W0_0_4_slope_intercept':np.polyfit([r['tau_low_end'] for r in exclude],[r['gain'] for r in exclude],1)}
    dump('wp3_recomputed.json',dose_stats)

    slack_out={}
    for name in ['small','deep']:
        raw=json.loads((ROOT/f'code/results/floor_slack_{name}.json').read_text())
        worlds=sorted({k.split('|')[0] for k in raw})
        rows=[]
        for world in worlds:
            a=[raw[f'{world}|FedNova|{s}'] for s in range(20,25)]
            b=[raw[f'{world}|FedNova+deep|{s}'] for s in range(20,25)]
            dif=np.array([aa['slack']-bb['slack'] for aa,bb in zip(a,b)])
            gain=np.mean([aa['F_test']-bb['F_test'] for aa,bb in zip(a,b)])
            rows.append(dict(world=world,slack_FedNova=np.mean([r['slack'] for r in a]),slack_deep=np.mean([r['slack'] for r in b]),slack_difference=np.mean(dif),positive_count=np.sum(dif>0),gain=gain,
                             cosine_FedNova=np.mean([r['cos'] for r in a]),residual_FedNova=np.mean([r['resid'] for r in a])))
        slack_out[name]={'worlds':rows,'spearman_slack_gain':stats.spearmanr([r['slack_difference'] for r in rows],[r['gain'] for r in rows]).statistic}
    dump('slack_recomputed.json',slack_out)

    # LM per-run metrics must be reducible from retained evaluation history.
    lm_checks=[]
    for r in DATA['lm1e_w0']:
        pc=np.array([h[1] for h in r['hist'][-4:]]).mean(axis=0)
        lm_checks.append({'arm':r['arm'],'seed':r['seed'],'max_pc_error':np.max(np.abs(pc-r['pc'])),'xent_error':abs(pc.mean()-r['xent'])})
    lm_tau=[]
    rawtau=[json.loads(line) for line in (ROOT/'code/results/lm/tau_start.jsonl').read_text().splitlines() if line.strip()]
    for world in ['X','H','S1']:
        rows=[r for r in rawtau if r['world']==world and 60<=r['seed']<=69]
        a=np.array([r['tau2'] for r in rows]);lm_tau.append({'world':world,'seeds':[r['seed'] for r in rows],'low':a[:,:10].mean(),'top':a[:,10:].mean()})
    dump('lm_checks.json',{'metric_reductions':lm_checks,'tau':lm_tau})
    print('Aggregate rows:',len(summaries),'paired metric rows:',len(pairs),'selected test family:',len(headlines))
    for key in ['C2_combined_FedNova+deep_minus_FedNova','WP2b_S2','C3_S2','LM1_COVER_minus_FedNova_xent','LM1_COVER_minus_FedNova_weak']:
        v=headlines[key];print(key,json.dumps(clean({k:v[k] for k in ['mean','sd_population','sd_sample','wins','t_one_sided','t_two_sided','sign_one_sided','wilcoxon_one_sided','bootstrap_percentile_95']})))
    print('WP3',json.dumps(clean(dose_stats)))
    print('slack',json.dumps(clean(slack_out)))
    print('LM tau',json.dumps(clean(lm_tau)))

if __name__=='__main__': main()
