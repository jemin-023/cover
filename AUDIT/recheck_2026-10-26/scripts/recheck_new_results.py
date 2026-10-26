"""Independent LM2 reductions; no repository imports. Retain every seed and failure."""
from pathlib import Path
import json, sys, collections, subprocess
OUT=Path(__file__).resolve().parents[1]; SRC=OUT/'source'
sys.path.insert(0,str(OUT.parent/'_deps'))
import numpy as np
from scipy import stats
RES=SRC/'code/results/lm'
def rows(prefix):
    return [dict(json.loads(line),_file=p.name) for p in sorted(RES.glob(prefix+'_w*.jsonl')) for line in p.read_text().splitlines() if line.strip()]
def summarize(d,less=True):
    d=np.array(d,float); x=d if less else -d; n=len(d)
    rng=np.random.default_rng(20261026)
    boot=np.mean(d[rng.integers(n,size=(100000,n))],axis=1)
    return dict(n=n,mean=float(d.mean()),sd=float(d.std(ddof=1)) if n>1 else None,median=float(np.median(d)),wins=int(sum(x<0)),differences=d.tolist(),t_two=float(stats.ttest_1samp(d,0).pvalue) if n>1 else None,t_one=float(stats.ttest_1samp(x,0,alternative='less').pvalue) if n>1 else None,sign_one=float(stats.binomtest(int(sum(x<0)),int(sum(x!=0)),alternative='greater').pvalue) if np.any(x!=0) else 1.,wilcoxon_one=float(stats.wilcoxon(x,alternative='less').pvalue) if np.any(x!=0) else 1.,bootstrap95=np.quantile(boot,[.025,.975]).tolist())
out={'pairs':{},'inventory':[],'reduction_errors':[],'blowups':{},'tuning':{},'cost':[],'d2':[]}
for tag in ['lm2e','lm2s','lm1e','xhw']:
    rr=rows(tag); by={}
    for r in rr:
        key=(r['world'],r['arm'],r['seed'])
        assert key not in by,(tag,key,'duplicate')
        assert r.get('ok',True),(tag,key,'diverged: handle explicitly')
        by[key]=r
        pc=np.mean([h[1] for h in r['hist'][-4:]],axis=0)
        errs=[np.max(np.abs(pc-r['pc'])),abs(pc.mean()-r['xent']),abs(pc.max()-r['worst']),abs(pc[3:].mean()-r['weak'])]
        out['reduction_errors'].append(dict(tag=tag,key=key,max_error=float(max(errs))))
    groups=collections.defaultdict(list)
    for r in rr: groups[(r['world'],r['arm'])].append(r)
    for (w,a),rs in sorted(groups.items()):
        out['inventory'].append(dict(tag=tag,world=w,arm=a,seeds=sorted(r['seed'] for r in rs),files=sorted({r['_file'] for r in rs}),hp=sorted({str(r['hp']) for r in rs}),sketch=sorted({r.get('sketch','all') for r in rs})))
        bad=[r['seed'] for r in rs if any(np.mean(c)>np.mean(r['base_pc']) for _,c in r['hist'])]
        out['blowups'][f'{tag}/{w}/{a}']=bad
    for w in sorted({k[0] for k in by}):
        arms=sorted({k[1] for k in by if k[0]==w})
        for a in arms:
            for b in ['FedNova-clip','FedNova']:
                if a==b or b not in arms: continue
                seeds=sorted(s for ww,aa,s in by if ww==w and aa==a and (w,b,s) in by)
                for metric in ['xent','weak','worst','acc','jitter']+[f'pc{i}' for i in range(5)]:
                    def val(r): return r['pc'][int(metric[2:])] if metric.startswith('pc') else r[metric]
                    d=[val(by[w,a,s])-val(by[w,b,s]) for s in seeds]
                    out['pairs'][f'{tag}/{w}/{a}-{b}/{metric}']=dict(seeds=seeds,**summarize(d,metric!='acc'))
for tag in ['lm2t','lm1t']:
    groups=collections.defaultdict(list)
    for r in rows(tag): groups[(r['world'],r['arm'],tuple(r['hp']))].append(r)
    out['tuning'][tag]=[dict(world=w,arm=a,hp=hp,seeds=sorted(r['seed'] for r in rr),mean=float(np.mean([r['xent'] for r in rr]))) for (w,a,hp),rr in sorted(groups.items())]
for line in (RES/'bench_cost.jsonl').read_text().splitlines():
    r=json.loads(line); t=r['top']; f=r['full']; c=r['ckpt']
    out['cost'].append(dict(batch=r['batch'],seq=r['seq'],top_full_flops=t['flops']/f['flops'],top_ckpt_flops=t['flops']/c['flops'],top_full_time=t['ms']/f['ms'],top_ckpt_time=t['ms']/c['ms'],allocated_full_over_top=r['analytic_top_full']*f['flops']/t['flops'],allocated_ckpt_over_top=.521*c['flops']/t['flops'],peak={k:r[k]['peak_mib'] for k in ['top','full','ckpt','sketch']}))
for r in [json.loads(s) for s in (RES/'separability.jsonl').read_text().splitlines()]:
    out['d2'].append(dict(seed=r['seed'],at=r['at'],schemes={s:dict(err=r[s]['cv']['err'],stored_signal=r[s]['cv']['err_sig'],recomputed_signal=(r[s]['cv']['err']-r[s]['noise_share'])/(1-r[s]['noise_share'])) for s in ['within','new']}))
def p(w,a,b='FedNova-clip',metric='xent',tag='lm2e'): return out['pairs'][f'{tag}/{w}/{a}-{b}/{metric}']
def mw(x): return x['n']==10 and x['mean']<0 and x['wins']>=8
out['criteria']={'M1':mw(p('X','COVER-clip')) and p('X','COVER-clip')['wilcoxon_one']<.05,'M2':mw(p('X','COVER-clip','FedNova')),'M3':mw(p('X','COVER-clip',metric='weak')),'M4':all(p(w,'COVER-clip',b)['mean']<=.005 for w in ['S1','H'] for b in ['FedNova','FedNova-clip']),'M5':not any(out['blowups'][f'lm2e/{w}/COVER-clip'] for w in ['X','S1','H']),'M6':mw(p('X','COVER-ckpt-clip')),'M7':mw(p('X','COVER-clip',tag='lm2s'))}
(OUT/'new_results.json').write_text(json.dumps(out,indent=2,allow_nan=False),encoding='utf-8')
print('criteria',out['criteria']);print('max reduction error',max(x['max_error'] for x in out['reduction_errors']))
for k in ['lm2e/X/COVER-clip-FedNova-clip/xent','lm2e/S1/COVER-clip-FedNova-clip/xent','lm2e/H/COVER-clip-FedNova-clip/xent','lm2s/X/COVER-clip-FedNova-clip/xent','lm2e/X/COVER-ckpt-clip-FedNova-clip/xent']:print(k,out['pairs'][k])
print('blowups',out['blowups']);print('cost',out['cost']);print('D2',out['d2'])
