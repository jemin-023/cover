"""Assemble the final audit, source-line inventories and additional paired reductions.

Run after inspect_data.py, coverage_floor_counterexample.py,
math_and_design_checks.py and recompute_results.py. No project code is imported.
"""
from pathlib import Path
import json,re,csv,sys
from collections import Counter,defaultdict
import build_audit_reports as b
ROOT=b.ROOT; OUT=b.OUT
sys.path.insert(0,str(OUT/'_deps'))
import numpy as np
from scipy import stats

def read(name):return json.loads((OUT/name).read_text(encoding='utf-8'))
def write(name,text):(OUT/name).write_text((b.polish(text) if name.endswith('.md') else text).strip()+'\n',encoding='utf-8')
def dump(name,obj):write(name,json.dumps(obj,indent=2,ensure_ascii=False))
def tab(headers,rows):
    def esc(x):return str(x).replace('|',' / ').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(esc(v) for v in row)+' |' for row in rows])

def literature():
    rows=[
      ('EmbracingFL','https://arxiv.org/html/2406.15125','CORRECT-BUT-IMPRECISE','The paper exists (2024 arXiv). Theorem1 is an upper stationarity bound with the quoted 14/(3s) variance term. This is not an all-estimator lower bound. The separate journal/DOI metadata in research notes were not independently authenticated.','The prior work has a method-specific upper error bound. Our distinct static lower-bound formulation requires the corrected Gaussian/posterior scope and does not establish a universal sequential impossibility.'),
      ('LEFF','https://papers.nips.cc/paper_files/paper/2025/file/972ce3dca0f2d4a6f4bffbec859dae78-Paper-Conference.pdf','CORRECT-BUT-IMPRECISE','Official NeurIPS2025 paper exists. Theorem1/Corollary1 contain an upper stationarity floor with average model-approximation error, heterogeneity and stochastic noise. It explicitly discusses efficiency/error trade-offs; calling it no trade-off is too broad.','LEFF provides a method-specific upper bound and discusses efficiency versus approximation error. We did not identify our exact stationary s-versus-s/2 proxy comparison there.'),
      ('InCo','https://arxiv.org/abs/2308.11464','CORRECT-BUT-IMPRECISE','Primary record confirms ICLR2024 and intra-model cross-layer gradient mixing. This supports a mechanism distinction, not an exhaustive priority claim for missing-block prediction.','InCo mixes cross-layer gradients for heterogeneous-model federated learning. Our static missing-client-block prediction formulation differs, but no exhaustive novelty claim is made.'),
      ('TimelyFL','https://arxiv.org/pdf/2304.06947','CORRECT-BUT-IMPRECISE','The CVPR2023 FedVision workshop paper exists. Algorithm3 sets epochs=max(floor((T-tcom)/tcmp),1) and depth ratio=min(T/(tcom+tcmp),1), confirming preference for full depth before reducing below one epoch. The method is experimentally tested; no theory or test should refer only to the isolated priority/crossover, not to the entire paper.','TimelyFL already prioritizes full depth while reducing local epochs toward one. Its experiments evaluate the scheduler, but we did not identify a controlled test or theorem isolating our exact equal-budget s-versus-s/2 comparison.'),
      ('SA-FL','https://proceedings.mlr.press/v235/yang24r.html','CORRECT-BUT-IMPRECISE','Official ICML2024/PMLR235 record confirms title, authors and worst-case PAC unlearnability under incomplete client participation, with server assistance. Never-participating clients unlearnable needs the worst-case learning setting.','SA-FL establishes a worst-case PAC limitation under incomplete client participation and studies server assistance; it does not state that every absent client is unpredictable in every distribution.'),
      ('Every Parameter Matters','https://proceedings.neurips.cc/paper_files/paper/2023/hash/526356453b7301c9b29aa0533f62bdef-Abstract-Conference.html','CORRECT','Official NeurIPS2023 record describes convergence dependence on a minimum coverage index and model-reduction noise, consistent with the cited contrast.',''),
      ('FedRevive','https://arxiv.org/abs/2511.00655','CORRECT-BUT-IMPRECISE','Primary record revised October2026 reports NeurIPS2026 acceptance. It uses a meta-learned data-free generator and knowledge distillation to exploit stale asynchronous updates. That is related to function-space memory, but is not an identity with the repository permanent-departure/public-anchor mechanism.','FedRevive is relevant prior work on data-free distillation of stale updates. Its mechanism overlaps with function-space memory, but exact equivalence to our departure experiment is not established.'),
      ('DepthFL','https://openreview.net/references/pdf?id=EpICgSoo2J','UNVERIFIABLE','An accessible primary manuscript describes depth-scaled models with knowledge distillation. The accepted-forum page returned a browser challenge; its final ICLR2023 metadata and exact accepted version were not independently authenticated in this audit.','DepthFL is related depth-heterogeneous federated learning with distillation. Final venue/version verification remains pending; this citation does not establish a missing-block Bayes lower bound.'),
      ('FedPLT','https://arxiv.org/html/2605.02337','CORRECT-BUT-IMPRECISE','The May2026 primary manuscript exists and describes an extension of a PIMRC2025 paper. Its cost model is full=(alpha+beta)tau P and partial=(alpha+beta r)tau P. This does not imply a universal two-to-one cost ratio; the full journal version is described as submitted.','FedPLT models partial-layer computation with explicit forward/backward cost parameters. Its ratio is configuration dependent; cite the2026 preprint separately from the PIMRC2025 predecessor.'),
      ('Belkin–Hsu–Xu','https://arxiv.org/pdf/1903.07571','CORRECT-BUT-IMPRECISE','The primary paper and SIAM2020 publication exist. Theorem1 studies independent standard Gaussian features, independent positive-variance Gaussian response noise and minimum-norm least squares on a fixed subset of p features. The precise regime formulas are restated below. The repository ridge/centered-gradient implementation is outside a literal application.','The exact Gaussian minimum-norm risk formula is prior work. Our guard is its algebraic population consequence under matching assumptions; empirical ridge cross-validation is a separate heuristic.'),
      ('Donahue–Kleinberg','https://ojs.aaai.org/index.php/AAAI/article/download/16669/16476','CORRECT-BUT-IMPRECISE','The AAAI2021 model-sharing paper exists and treats optimal personalized fine-grained sharing and coalition stability. Personalized utility conclusions do not transfer merely by voting the optimal models into one shared model. The separate NeurIPS2021 optimality paper must not be conflated with it.','The matching personalized shrinkage weights are prior work; their pi-weighted average has our target-estimator identity. We do not inherit a coalition-stability theorem for one shared aggregate.'),
      ('FedNova','https://arxiv.org/abs/2007.07481','CORRECT-BUT-IMPRECISE','Primary title/authors and objective-inconsistency/normalization mechanism agree; NeurIPS2020 is supported by its proceedings context. Its normalization analysis does not by itself establish universal dropout robustness or a coverage-history floor.','FedNova supplies local-work normalization and the objective-inconsistency baseline. Partial-work recovery is an additional implementation assumption, and our sequential impossibility claim is withdrawn.'),
      ('MIFA','https://arxiv.org/abs/2106.04159','CORRECT-BUT-IMPRECISE','Primary paper exists and studies memory-based federated learning with device unavailability. This is relevant to stale-report reuse. It is not proof that CHORUS dominates it under nonlinear training or that all memory policies keep the claimed sequential floor.','MIFA is the relevant memory-based unavailable-device baseline. Our stored experiments support only their specified configurations and do not establish universal superiority or a common sequential lower bound.'),
      ('FedVARP','https://proceedings.mlr.press/v180/jhunjhunwala22a.html','CORRECT','Official UAI2022/PMLR180 record confirms title/authors and server-side variance reduction for partial client participation. This supports the cited control-variate relationship.',''),
      ('FFA-LoRA','https://arxiv.org/abs/2403.12313','CORRECT-BUT-IMPRECISE','Primary record confirms ICLR2024, Youbang Sun et al., freezing initially nonzero A and training zero-initialized B. Shared gradient-SVD initialization is a repository variant; exact aggregation does not guarantee equal accuracy.','FFA-LoRA is prior work that freezes A and trains B. Our shared gradient-SVD initialization is a variant; we claim matrix-aggregation exactness, not a universal no-accuracy-loss theorem.')]
    for i,(name,url,v,detail,fix) in enumerate(rows,1):
        b.add(f'L{i:02}',f'SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / {name}',name+' prior-work comparison',v,None if v=='CORRECT' else 'S1',detail,'Source checked on2026-10-25; preprint and publication years are different metadata.','A citation comparison cannot validate the repository theorem or prove that no prior work exists.','Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.',fix,'Primary source: '+url)
    text=['# Literature and novelty audit','', 'Primary sources checked on2026-10-25. No inspected source was found to state the repository’s exact corrected static observation theorem as an FL theorem. That is a bounded search result, not certification of priority. The proposed sequential/all-rules theorem is invalid as written, so it cannot support the claimed novelty difference. Overall novelty risk is **high** for the mathematical formulas and at least **medium-high** for the scheduling recommendation.','',tab(['Paper','Verdict','Primary source and finding'],[(n,v,f'[{n}]({u}). {d}') for n,u,v,d,c in rows]),'',
      '## Belkin–Hsu–Xu Theorem1: mathematical statement in audit notation','',
      'For n independent samples, x~N(0,I_D), y=x^T beta+sigma epsilon with epsilon~N(0,1) independent and sigma>0, retain a fixed p-coordinate subset T and fit the minimum-norm least-squares predictor. Set q=||beta_(T complement)||²+sigma². The independent-test prediction risk is q[1+p/(n-p-1)] when p<=n-2; it is infinite for n-1<=p<=n+1; and is ||beta_T||²(1-n/p)+q[1+n/(p-n-1)] when p>=n+2. This is a mathematical restatement, not a verbatim quotation. [Primary theorem](https://arxiv.org/pdf/1903.07571).', '',
      'The repository reduction takes all r whitened predictor coordinates and sums this scalar-response result over response coordinates. The independent Wishart derivation and numerical checks are in A07-P7.4. Estimating centering, adding ridge, using correlated fitting clients or reusing noisy offsets changes the problem. A positive residual variance is needed for the divergent expected risk. The population inequality R²>r/(n-1) is an immediate rearrangement; low-medium novelty risk for that rearrangement is too optimistic.','',
      '## API sources','',
      '[Flower Strategy](https://flower.ai/docs/framework/1.27/en/ref-api/flwr.serverapp.strategy.Strategy.html) documents the Message-API strategy/start structure and3600-second default timeout. [MetricRecord](https://flower.ai/docs/framework/ref-api/flwr.app.MetricRecord.html) accepts int/float values or their lists; string block names belong in configuration metadata. The latest opened page displayed v1.40.x, so the repository’s historical v1.41.x check is unverified. [PEFT LoraConfig](https://huggingface.co/docs/peft/en/package_reference/lora) documents module suffix matching and Conv1D orientation. No installed Flower deployment or pinned-version integration test was executed.','',
      '## Additional NOVELTY rows','',
      tab(['Claim group','Verdict','Scope/replacement'],[
        ('Multivariate meta-analysis: Riley2009, Jackson2011/2017, Copas2018; co-kriging','UNVERIFIABLE','The exact bibliographic entries and specific passages were not independently opened. Gaussian conditioning itself is derived in the ledger. Replacement: “Borrowing uses classical conditional prediction; these additional citations require source-level verification.”'),
        ('Breiman–Freedman1983; Hastie et al.2022','UNVERIFIABLE','The exact formula attribution to these additional sources was not checked; Belkin–Hsu–Xu was checked. Replacement: “The verified exact risk source here is Belkin–Hsu–Xu Theorem1.”'),
        ('FedHera; LOGIT','UNVERIFIABLE','Repository itself marks inaccessible sources; no reliable full-text check established. Replacement: “These are unverified leads and cannot support a novelty clearance.”'),
        ('CROWD; FedAR; FedEcho; FedPAC; Fed-pilot; ZorBA; Cummings caps; payments/strategyproof and un-preconditioning citations','UNVERIFIABLE','Exact equivalence claims and metadata for these lower-priority killed ideas were not independently established. Replacement: “These are related-work leads for abandoned ideas, not verified equivalence or priority conclusions.”'),
        ('No prior equal-compute test or coverage floor exists','UNVERIFIABLE','A finite search cannot establish absence. Replacement: “No exact match was identified among the sources inspected in this audit; classical formulas and TimelyFL’s depth priority materially constrain novelty.”')]),'',
      '## Bibliography metadata inventory','', 'Each .bib entry has a verdict in bibliography_inventory.csv/json. CORRECT entries below mean checked title/year/venue at the indicated primary source; unverified entries are not alleged to be false. Titles and author lists containing “others” are intentionally incomplete. The key mathematical recent papers (including Belkin–Hsu–Xu and the coverage-prior comparisons) are discussed outside references.bib and should be added before submission.']
    verified={
      'sun2024ffalora':('CORRECT','https://arxiv.org/abs/2403.12313','ICLR2024 title, authors, year confirmed'),
      'wang2020fednova':('CORRECT','https://proceedings.neurips.cc/paper/2020/hash/564127c03caab942e503ee6f810f54fd-Abstract.html','Official NeurIPS2020 proceedings confirms title, authors and venue/year'),
      'gu2021mifa':('CORRECT','https://proceedings.neurips.cc/paper_files/paper/2021/hash/64be20f6dd1dd46adf110cf871e3ed35-Abstract.html','Official NeurIPS2021 proceedings confirms title, authors and venue/year'),
      'jhunjhunwala2022fedvarp':('CORRECT','https://proceedings.mlr.press/v180/jhunjhunwala22a.html','UAI2022, volume180 confirmed'),
      'donahue2021modelsharing':('CORRECT','https://ojs.aaai.org/index.php/AAAI/article/download/16669/16476','AAAI2021 title/authors confirmed'),
      'zhang2024fedit':('CORRECT-BUT-IMPRECISE','https://arxiv.org/abs/2305.05644','Primary title/Jianyi Zhang/year of revision confirmed; ICASSP venue not independently authenticated')}
    bib=(ROOT/'01_research/references.bib').read_text(encoding='utf-8')
    inv=[]
    for entry in re.split(r'(?=^@)',bib,flags=re.M):
        m=re.match(r'@(\w+)\{([^,]+),',entry)
        if not m:continue
        key=m[2];v,url,why=verified.get(key,('UNVERIFIABLE','','This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass.'))
        title=re.search(r'title=\{([^\n]+?)\},',entry,re.S)
        inv.append(dict(key=key,type=m[1],verdict=v,source=url,evidence=why,entry=entry.strip(),correction='' if v=='CORRECT' else f'[{key}] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.'))
    dump('bibliography_inventory.json',inv)
    with (OUT/'bibliography_inventory.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=inv[0]);w.writeheader();w.writerows(inv)
    text+=['',tab(['Key','Verdict','Evidence'],[(r['key'],r['verdict'],r['evidence']) for r in inv])]
    write('06_literature_claims.md','\n'.join(text))

def extra_reductions():
    out=[]
    for name in ['server_adam_e17','server_mom_e18']:
        data=json.loads((ROOT/f'code/results/{name}.json').read_text())['runs']
        groups=defaultdict(dict)
        for r in data:
            arm='|'.join([r['method'],r['pi'],r['setup']])
            groups[(r['world'],arm)][r['seed']]=r
        for world in sorted(set(w for w,a in groups)):
            refs=[a for w,a in groups if w==world and 'FedNova' in a and '|unif|' in a]
            for ref in refs:
                for w,arm in groups:
                    if w!=world or arm==ref:continue
                    seeds=sorted(set(groups[(w,arm)])&set(groups[(w,ref)]))
                    for metric in ['xent','worst','mean','mixt','jitter']:
                        if not all(metric in groups[(w,arm)][s] and metric in groups[(w,ref)][s] for s in seeds):continue
                        d=np.array([groups[(w,arm)][s][metric]-groups[(w,ref)][s][metric] for s in seeds])
                        out.append(dict(dataset=name,world=w,arm=arm,reference=ref,metric=metric,seeds=seeds,mean=float(d.mean()),sd_sample=float(d.std(ddof=1)),wins=int(np.sum(d<0 if metric in ['xent','jitter'] else d>0)),differences=d.tolist()))
    dump('later_baseline_pairs.json',out)
    s=read('stats_output.json')['C1_L'];p=float(stats.norm.cdf(-s['mean']/s['sd_sample']))
    d1=dict(C1_L_estimated_per_seed_win_probability=p,posthoc_binomial_power_at_least8of10=float(stats.binom.sf(7,10,p)))
    # Unequal variances demonstrate that simple covered means are not generally optimal.
    vv=np.array([1.,9.])
    d1['heteroscedastic_location_mean_variance']={'observed_variances':vv.tolist(),'simple_mean_variance':float(vv.sum()/4),'GLS_variance':float(1/np.sum(1/vv))}
    d1['boundary_floor']={'n1_pi_half_gaussian':.5**2+.5**2/1,'out_empty':sum([]),'n0_unknown_flat_mean':'improper posterior; formula undefined'}
    dump('additional_checks.json',d1)
    return out

def protocol_checks():
    import recompute_results as rr
    rr.read_runs()
    out={}
    def diff(ds,w,a,ref='FedNova',metric='xent',limit=None):
        seeds,d=rr.delta(ds,w,a,ref,metric)
        return d[:limit] if limit else d
    def coverage_rule(ds,arm,limit=None,winbar=8):
        details=[]
        for world in ['S2','REV','O','L']:
            x=diff(ds,world,arm,limit=limit);m=diff(ds,world,arm,metric='mixt',limit=limit)
            details.append(dict(world=world,mean=float(x.mean()),wins=int((x<0).sum()),mixture=float(m.mean()),passes=bool(x.mean()<0 and (x<0).sum()>=winbar and m.mean()>=-.005)))
        guard={k:float(diff(ds,'S1',arm,metric=k,limit=limit).mean()) for k in ['worst','mean']}
        return dict(worlds=details,S1=guard,passes=all(x['passes'] for x in details) and all(abs(x)<=.01 for x in guard.values()))
    out['C1_H1']=coverage_rule('confirm_c1','FedNova+deep')
    out['C2_H1r_first10']=coverage_rule('confirm_c2','FedNova+deep',10)
    out['C2_H1_20_with_guardrails']=coverage_rule('confirm_c2','FedNova+deep',winbar=15)
    out['WP2_H7']=coverage_rule('wp2_table','FINAL')
    out['C3_H9']=coverage_rule('confirm_c3_ckpt','deep-ckpt')
    for label,arm in [('H5','OFS+CKg a.2'),('H6','NovaCKg')]:
        details=[]
        for w in ['S2','O','L']:
            d=diff('wp2_guard',w,arm,metric='worst');x=diff('wp2_guard',w,arm)
            details.append(dict(world=w,worst_mean=float(d.mean()),worst_wins=int((d>0).sum()),Fpi_mean=float(x.mean()),passes=bool(d.mean()>=.01 and (d>0).sum()>=8 and (label=='H5' or x.mean()<=.01))))
        rev=float(diff('wp2_guard','REV',arm,metric='worst').mean())
        out['WP2_'+label]=dict(worlds=details,REV_worst_mean=rev,passes=all(x['passes'] for x in details) and rev>=-.005)
    for label,ds,arm in [('H8','wp2_table_M','FINAL'),('H8prime','wp2_table_M2','FINAL-OFSg')]:
        worst=diff(ds,'M',arm,'FINAL-noCK','worst');x=diff(ds,'M',arm,'FINAL-noCK');base=diff(ds,'M',arm)
        out['WP2_'+label]=dict(worst_mean=float(worst.mean()),worst_wins=int((worst>0).sum()),Fpi_mean=float(x.mean()),versus_FedNova=float(base.mean()),passes=bool(worst.mean()>=.01 and (worst>0).sum()>=8 and x.mean()<=.01 and base.mean()<0 and (base<0).sum()>=8))
    for label,ref,key in [('G1','FedNova','xent'),('G2','FedNova','weak'),('G3','top-same','xent')]:
        d=diff('lm1e_w0','X','COVER',ref,key)
        out['LM1_'+label]=dict(mean=float(d.mean()),wins=int((d<0).sum()),passes=bool(d.mean()<0 and (d<0).sum()>=8))
    dump('protocol_rule_checks.json',out)
    return out

def stats_report():
    ss=read('stats_output.json'); inventory=read('seed_inventory.json')
    rows=[]
    names=['C2_combined_FedNova+deep_minus_FedNova','WP2b_S2','C3_S2','C3_L','LM1_COVER_minus_FedNova_xent','LM1_COVER_minus_FedNova_weak']
    for name in names:
        r=ss[name]
        rows.append([name,r['n'],f"{r['mean']:.6f}",f"{r['sd_sample']:.6f}",r['wins'],f"{r['t_one_sided']:.6g}",f"{r['t_two_sided']:.6g}",f"{r['sign_one_sided']:.6g}",f"{r['wilcoxon_one_sided']:.6g}",str([round(x,6) for x in r['bootstrap_percentile_95']])])
    # Each named hypothesis token is counted separately; repeated appearances collapse.
    work=(ROOT/'WORKLOG.md').read_text(encoding='utf-8')
    hypotheses=sorted(set(re.findall(r'\b(?:H[1-9](?:r|-[A-Za-z0-9]+|[′\u2032])?|G[1-5]|P[1-4]|Q[12]|K-[abc]|X[12])\b',work)))
    dump('hypothesis_inventory.json',dict(named_tokens=hypotheses,count=len(hypotheses),caution='Lower bound on named criteria, not a complete prospectively defined testing family.',selected_statistical_comparisons=len(ss),available_pair_metric_rows=len(read('recomputed_pairs.json'))))
    groups=defaultdict(set)
    for r in inventory:groups[r['dataset']].update(r['actual_seeds'])
    seedrows=[(k,','.join(map(str,sorted(v)))) for k,v in sorted(groups.items())]
    text=['# Statistics and experimental protocol','',
      'All tests below use paired per-seed differences. Negative differences favor the candidate for losses. Sample SD uses ddof=1; population SD is also retained in the machine-readable outputs. Bootstrap intervals resample independent seeds (30,000 resamples, fixed audit RNG); no worlds are treated as independent replicates within a seed.','',
      tab(['Comparison','n','Mean','Sample SD','Wins','t one-sided','t two-sided','Sign one-sided','Wilcoxon one-sided','Bootstrap95%'],rows),'',
      'C2 averages the four heterogeneous worlds within each seed before testing, so n=20, not80. Its source p=5.5e-8 is correctly a one-sided t-test. The worlds share data-generation seeds and schedules, so world p-values cannot be multiplied as independent evidence. The source correctly labels its pooled quantity per seed.','',
      'LM1 is sensitive to seed66. Its sign test supports a higher win probability (one-sided p=.0107422; two-sided .0214844), while its mean t-test and bootstrap do not establish a negative population mean. Wilcoxon one-sided p=.0419922 tests a different symmetry/location hypothesis. Removing seed66 gives an exploratory mean -.090984 but is not a valid confirmatory replacement. The raw run is retained. C3 S2 has8/10 wins, sign p=.0546875, despite its t-test passing .05; C3 L has9/10 but t p=.0963. Win criteria and significance criteria must not be interchanged.','',
      '## Seed hygiene','',tab(['Dataset','Actual seed IDs'],seedrows),'',
      'seed_inventory.json lists every dataset/world/arm and both stored and actual seeds. Harness JSON stores local indices; audit offsets are C1+10, C2+20, WP2+40, WP3+20, C3+50. LM IDs are already actual. floor_slack uses20–24 and is separately reduced in slack_recomputed.json. tau files list their own start/end samples. Earlier E6/E8/E10–E16 rounded text usually says3 seeds; toy_v3 says5, but exact seed-level outcomes are absent.','',
      'Tuning100–102 (LM100–101) is disjoint from evaluation seeds in the retained confirmatory runs. Exploratory0–9 selected ideas; C1 used10–19; C2 used20–39; WP2 used40–49; C3 used50–59; LM X used60–69. WP3 reused20–29 with a new generator; slack reused20–24. These are not entirely fresh random-seed replications. All arms within each comparison intentionally share seeds for pairing. The partial H/S1 LM tuning files do not constitute completed H/S1 evaluation. X has all four settings at both tuning seeds for each of three tuned arms; the extra four rows in lm1t_w0 are H/FedNova seed100, not duplicate X selection.','',
      '## Recorded rules versus labels','',tab(['Experiment','Verdict on rule','Timing/interpretation'],[
        ('C1','CORRECT: WIN not achieved; L7/10 misses8/10','D1 post-hoc estimated power approximately.62 does not reverse failure.'),
        ('C2','CORRECT: H1r,H1-comb,K-a,K-b and guardrails pass','New20–39 seeds. 20-seed extension and diagnostics explicitly separated from original10-seed criterion.'),
        ('WP2a H5/H6','CORRECT: H5 met, H6 no benefit','H5 asks worst accuracy, so loss/mixture costs still make a trade-off.'),
        ('WP2b H7/H8/H8′','CORRECT: H7 met; H8/H8′ not met','M/M2 negative borrowing outcomes retained; H7 does not require winning every comparison arm.'),
        ('WP3 P1–P4','CORRECT: recorded thresholds met','Dose/tau correlations are across8 world summaries; not80 independent clients or seeds.'),
        ('WP3b Q1/Q2','CORRECT: Q1 deep passes, small L fails; Q2 deep fails','No validated loss-slack predictor. Directional identity evidence is overstated.'),
        ('C3 H9','CORRECT on metrics; UNSUPPORTED as checkpointing validation','H9 omits worst-client improvement; the loss-only WIN label is internally consistent.'),
        ('LM1 G1–G3','CORRECT on rule; uncertain mean effect','WIN requires negative means and>=8/10, not p<.05. G4/G5 separately incomplete.'),
        ('Historical pre-run chronology','UNVERIFIABLE','The snapshot is ordered newest first and contains protocols, but provides no immutable timestamp attestation.')]),'',
      '## Multiplicity','',f'The document contains {len(hypotheses)} distinct recognizable hypothesis/criterion tokens ({", ".join(hypotheses)}), plus49 numbered scoreboard claim families, subclaims and many exploratory sweeps. The raw reduction produces1,496 paired metric rows. These counts are not interchangeable with a predeclared hypothesis family. An exact project-wide multiplicity count is not recoverable from a mutable exploratory log. The audit reports a38-comparison diagnostic Holm family and Bonferroni sensitivities for100 and500 tests; the family includes correlated outcomes and an explicitly exploratory seed-removal analysis, so it is not a retrospective cure for selection.','',
      tab(['Comparison','Raw one-sided t p','Holm38','Bonferroni100','Bonferroni500'],[(n,ss[n]['t_one_sided'],ss[n]['holm_selected_family'],ss[n]['bonferroni_100'],ss[n]['bonferroni_500']) for n in names]),'',
      'C2 pooled and WP2b S2 remain strong under these corrections. LM1’s mean does not pass even unadjusted; its weak-domain t p loses significance under Holm38. C3’s smaller effects are not uniformly robust. All unadjusted and adjusted results are retained in stats_output.json.','',
      '## Tuning and compute fairness','',
      'The main harness uses7 momentum settings (plain plus lr .1/.3/1 with beta .5/.9) and5 Adam settings. FedNova, A5, MIFA and proposed variants generally search12; CHORUS searches7 momentum settings after its earlier Adam negative result; FedAdam searches5; naive references1. The headline FedNova/proposed grid is matched, but “every arm gets the same grid” is false. Local lr, rounds and architecture are fixed rather than jointly tuned for every arm. LM X uses the same four momentum settings and100/101 for its three tuned arms. “Strongest tuned baseline” means best in these recorded grids, not strongest possible method.','',
      'The equal-FLOP claim uses an ideal cost model, not an execution counter. Dense MLP gradients and secant passes are material; C3 implements no checkpointing. Stochastic rounding has the stated expectation over a uniform draw, but its stream is deterministic by round/client and shared across seeds; zero-step rounds are excluded from reporting. Mid-round truncation changes expected completed work. The LM allocator uses .704 although measured rounded timing gives about.750. See05_design_numbers.md.','',
      '## External validity','',
      'The numpy3-layer and6-layer MLPs establish controlled outcomes for shifted teachers, short local SGD and five client identities. They do not establish Gaussian iid client gradients, global smoothness/PL, low-rank offset distributions or real-device costs. GPT-2 X extends evidence to real text domains but only40 rounds, one model, ten seeds, an initialization that obtains full gradients from weak clients, and a fragile mean. It does not validate checkpointing, outages/departure, arbitrary domains, privacy guarantees or Flower deployment.']
    text+=['','Independent literal-rule calculations are retained in protocol_rule_checks.json, including all world means, win counts, mixture/S1 guardrails and the LM1 G1–G3 outcomes.']
    write('04_stats_recompute.md','\n'.join(text))

def design_report():
    d=read('math_design_output.json')['design']
    rows=[
      ('Small-net FFA payload','64→1,088','8*8 top;8*(64+64+8)=1,088 full','CORRECT'),
      ('GPT-2 B payload','49k→295k',f"{d['top2_floats']:,}→{d['full_floats']:,} floats;1,474,560 fp32 bytes full",'WRONG for implemented modules'),
      ('Body-only transformer ratio','.58','(1+2/12)/2=.583333','CORRECT as simplified model'),
      ('LM analytic ratio','.704',f"180,512,256/256,574,976={d['analytic_ratio']:.9f}",'CORRECT arithmetic; approximate cost model'),
      ('LM timing ratio','.751','43.6/58.1=.750430 from rounded recorded timings','CORRECT-BUT-IMPRECISE; raw timer run not repeated'),
      ('Activation memory','1.4GB/.23GB','1.396703232/.232783872 decimalGB from the supplied heuristic','CORRECT-BUT-IMPRECISE'),
      ('Ideal3-layer step MACs','12.5k/6.2k/18.1k','12,480/6,208/18,112','CORRECT arithmetic for efficient FFA proxy'),
      ('Ideal6-layer step MACs','24k/12k','24,000/11,968; ratio2.00535','CORRECT arithmetic for same proxy'),
      ('C3 allocator','.343','6.2/18.1=.342541436; two-step zero allocation probability .314917127','CORRECT arithmetic; checkpoint execution UNSUPPORTED'),
      ('C3 memory parity','unchanged','No peak memory record and no checkpointing implementation in C3','UNSUPPORTED'),
      ('Server memory','bufferD; memory-boundKD','Basic COVER/checkpointing need bufferD; KD offsets belong only to optional memory/borrowing','WRONG categorization'),
      ('Server computation','linear or guard ridge solves','Linear received-block aggregation for COVER; ridge guard only optional borrowing','WRONG categorization'),
      ('Extra gradients','0','SVD sketch startup and implemented split/secant diagnostics must be counted','WRONG end-to-end')]
    text=['# Design and overhead audit','',tab(['Quantity','Repository','Independent reconstruction','Verdict'],rows),'',
      'GPT-2 has c_attn768→2304, attention c_proj768→768, and MLP c_proj3072→768. With A fixed, B has rank times output dimension, so8*(2304+768+768)=30,720 trainable scalars/layer. The shorter c_proj target suffix matches both projection modules. The attention-only payload would be8*(2304+768)*12=294,912, which explains the stale number.','',
      'The activation heuristic per layer is s*b*h*(34+5*a*s/h), using s512,b4,h768,a12. Multiplication by12 or2 gives the table; it is not a measured total VRAM figure. Checkpointing includes boundaries and implementation-specific buffers, so “unchanged” memory is not established.','',
      'The ideal3-layer efficient-FFA full step has forward5,632 + input backprop4,608 + projected inputs1,152 + B gradients1,088 =12,480 MAC/sample; top-only5,632+512+64=6,208. Adding a full forward gives18,112. For the6-layer16→48→48→48→48→48→8 net, forward10,368 + input-back9,600 + projected inputs2,048 + B gradients1,984=24,000; top-two10,368+384+768+448=11,968. These reproduce the design approximations.','',
      'Actual smallnet code forms dense weight gradients before projecting them. Its base full dense forward/backward work is15,872 MAC/sample versus6,144 top-only, before adapter reconstruction and projection. It also splits local training into two half-batch trajectories and evaluates a full-batch secant after local work. Independent matrix-multiply accounting for the core adapter and batch32 gives2,063,872 MAC for a2-step full round versus1,540,608 for a4-step top round (ratio1.340), and1,339,904 for1-step full versus899,584 for2-step top (ratio1.489). These counts exclude elementwise, optimizer and Python costs, but already refute equality of implemented matrix multiplication work.','',
      'Rounding E floor(cs+U)=cs is exact for U uniform on[0,1). With crash probability d and uniform truncation, E completed|allocated s=(1-d/2)s-d/2 for s>=1. For random allocation S, E completed=(1-d/2)E S-(d/2)P(S>0). Thus equal nominal expected steps times an ideal cost does not imply equal delivered work. Device availability, zero allocation and surviving partial work need separate accounting.','',
      'The reported LM analytic .704 allocates about93.75% of the time budget predicted by the rounded .7504 timing ratio. This is conservative in that timing model; it still is not a measurement of equal total compute. Server tuning and SVD startup are not included in the per-round proxy.','',
      'Official API verification and its version limitation are in06_literature_claims.md. Numeric block IDs are valid MetricRecord lists; string block names require ConfigRecord. A hard device crash cannot be assumed to return partial work merely because a simulation returns an update. No actual Flower network execution was validated.','',
      'Reproduction: scripts/math_and_design_checks.py → math_design_output.json. Source review: code/smallnet.py, code/deepnet.py, code/lm/fedlora.py, code/kill/confirm_c3_ckpt.py.']
    write('05_design_numbers.md','\n'.join(text))

def numerical_trace():
    ss=read('stats_output.json');ag=read('recomputed_aggregates.json');pairs=read('recomputed_pairs.json')
    def aggregate(dataset,world,arm,key):
        return next(r for r in ag if (r['dataset'],r['world'],r['arm'],r['metric'])==(dataset,world,arm,key))['mean']
    def pair(dataset,world,arm,key):
        return next(r for r in pairs if (r['dataset'],r['world'],r['arm'],r['metric'])==(dataset,world,arm,key))
    lines=['# Numerical trace','',
      'This report is backed by4,455 independent aggregate rows and1,496 paired metric rows in recomputed_aggregates.json/csv and recomputed_pairs.json/csv. Each pair includes actual seed IDs and every difference. The audit imports no project reducer or training module. Means and SDs were calculated anew from retained JSON/JSONL; text-only records are explicitly weaker evidence.','',
      '## Corrections that change a number or its interpretation','',tab(['Location','Reported','Audit','Verdict'],[
        ('SUBMISSION3 gaps','.22 and .22','.197 and .202 from displayed values, approximately .20 each','WRONG'),
        ('SUBMISSION5.5 fixed weak client','Improves every world; worst+.5–1.8pts','IID client4=-.39875pts; worst=+.0825pts. They are different quantities.','WRONG'),
        ('GPT-2 uplink','49k→295k','61,440→368,640 for the implemented3 modules/layer','WRONG'),
        ('HB fixed effective step','No horizon increase','R19→19.6667→19.9474 at beta0/.5/.9 and alpha_eff*h=.1','WRONG'),
        ('ScoreboardC2 weights','p*tau*rho','tau*rho when rho already includesp','WRONG under defined rho'),
        ('SUBMISSION5.3 Delta heading','Delta F_pi vs COVER','Numbers are COVER minus comparator','CORRECT-BUT-IMPRECISE'),
        ('LM1 p=.5','Mean improvement / WIN','two-sidedp=.51883; literal mean/win rule passes, significant mean not shown','CORRECT-BUT-IMPRECISE'),
        ('C3 memory-bound recommendation','Measured checkpointed equal-FLOP gain','Stored metrics reproduce, but checkpointing/memory/actual costs were not measured','UNSUPPORTED'),
        ('README/SUBMISSION no LM run','No big-model evidence','Ten-seed GPT-2 X records exist; other real-device claims remain untested','WRONG / stale'),
        ('E2–E4','Historical diagnostic numbers','No separately retained underlying result files','UNVERIFIABLE'),
        ('E5–E16','Means, SDs and win claims','Mostly rounded text without per-seed records; cannot independently recompute all statistics','UNVERIFIABLE as raw statistics')]),'',
      'The guarded OFS mixture cost in L is .0217 (about2 points), so that sentence is supported; the3-point loss belongs to OFS alone, a different arm. The source +.08 guarded-L F_pi value also matches +.0842. These candidate discrepancies were checked and discarded.','',
      '## C2 and controls','',tab(['Comparison','Mean','Sample SD','Wins/n','one-sided t p'],[(n,f"{ss[n]['mean']:.9f}",f"{ss[n]['sd_sample']:.9f}",f"{ss[n]['wins']}/{ss[n]['n']}",f"{ss[n]['t_one_sided']:.9g}") for n in ss if n.startswith('C2_')]),'',
      '## WP2b table reconstructed from JSON','']
    arms=sorted(set(r['arm'] for r in ag if r['dataset']=='wp2_table'))
    rows=[]
    for arm in arms:
        rows.append([arm]+[f"{aggregate('wp2_table',w,arm,'xent'):.6f}" for w in ['S2','REV','O','L']]+[f"{aggregate('wp2_table','S2',arm,m):.6f}" for m in ['worst','mixt']])
    lines+=[tab(['Arm','FpiS2','FpiREV','FpiO','FpiL','worstS2','mixtS2'],rows),'',
      'Additional WP2a/M/M2 metrics, means, SDs and win counts are all present in the aggregate/pair files, identified by dataset and world. RequirementR2 compares NoWeak with FINAL/FedNova, R3 comparesO versusS2 and departed-client metrics inL. The next table recalculates these directly.','']
    rrows=[]
    for arm in ['NoWeak','FedNova','FINAL','FedAvg-n naive']:
        if arm not in arms:continue
        rrows.append([arm,f"{aggregate('wp2_table','S2',arm,'weak_pc'):.6f}",f"{aggregate('wp2_table','S2','NoWeak','xent')-aggregate('wp2_table','S2',arm,'xent'):.6f}",f"{aggregate('wp2_table','O',arm,'xent')-aggregate('wp2_table','S2',arm,'xent'):.6f}",f"{aggregate('wp2_table','L',arm,'c4'):.6f}",f"{aggregate('wp2_table','L',arm,'c4x'):.6f}",f"{aggregate('wp2_table','S2',arm,'pc0')-aggregate('wp2_table','S2',arm,'worst'):.6f}"])
    lines+=[tab(['Arm','Weak accuracy','NoWeak-arm Fpi','O-S2 Fpi','L client4acc','L client4CE','S2 client0-worst gap'],rrows),'','## WP3 and slack','']
    wp=read('wp3_recomputed.json')
    lines+=[tab(['World','Gain','Wins','Worst diff','Client4 diff','tau_low_end'],[(r['world'],f"{r['gain']:.9f}",r['gain_wins'],f"{r['worst_diff']:.9f}",f"{pair('wp3_deepnet',r['world'],'FedNova+deep','c4')['mean']:.9f}",f"{r['tau_low_end']:.9g}") for r in wp['worlds']]),'',f"Dose Spearman={wp['spearman_dose_six']:.9f}; all-world tau Spearman={wp['spearman_tau_all']:.9f}; excludingW0_0.4={wp['spearman_tau_excluding_W0_0_4']:.9f}. Slope/intercept={wp['fit_all_slope_intercept']}. Excluding the high-top-dose world is a sensitivity analysis, not an improved confirmatory result.",'']
    slack=read('slack_recomputed.json')
    lines+=[tab(['Net','World','Top slack','Deep slack','Positive/5','Cosine','Residual'],[(net,r['world'],f"{r['slack_FedNova']:.6f}",f"{r['slack_deep']:.6f}",r['positive_count'],f"{r['cosine_FedNova']:.6f}",f"{r['residual_FedNova']:.6f}") for net in slack for r in slack[net]['worlds']]),'','## C3 and LM1','',tab(['Comparison','Mean','Sample SD','Wins/n','two-sided t p'],[(n,f"{ss[n]['mean']:.9f}",f"{ss[n]['sd_sample']:.9f}",f"{ss[n]['wins']}/{ss[n]['n']}",f"{ss[n]['t_two_sided']:.9g}") for n in ss if n.startswith('C3_') or n.startswith('LM1_COVER_minus_FedNova')]),'',
      'LM1 reported ±.175 is sampleSD. Its9/10 mean-loss wins are real; its .5 rounded p is the two-sided paired t-test. Token accuracy, worst CE and mixture CE must not be confused with the smallnet accuracy fields. lm_checks.json independently verifies each retained per-client CE against the last four stored evaluations.','',
      '## E1–E19 historical source register','']
    historical=[
      ('E1','check_identities.txt','CORRECT-BUT-IMPRECISE','Identity residual2.5e-15, influence.9506, ceiling.402847, MSE.2632/.2741/.3115, Kalman.095125 are printed. Independent new algebra/KKT checks verify formulas, not the exact old random residuals.'),
      ('E2','WORKLOG only','UNVERIFIABLE','2.39/2.36, .138/.258,9.78/3.38,4.49/3.20 have no separately retained v1 output.'),
      ('E3','WORKLOG only; later toy_sim_v3 is a changed implementation','UNVERIFIABLE','v2 was not separately logged. v3 cannot independently reproduce the earlier v2 results.'),
      ('E4','WORKLOG only','UNVERIFIABLE','Scratch diagnostic explicitly not kept:118–455 versus1.57, .28→.40, and related calibration numbers cannot be recomputed.'),
      ('E5','toy_sim_v3.txt; diag_drift_v3.txt','UNVERIFIABLE','Rounded5-seed table traces .269/.353,.059/.258,.82/3.38,2.72/4.10,2.46/2.53; no seed rows for a fresh mean/SD calculation.'),
      ('E6a','smallnet_e6a.txt','UNVERIFIABLE','Error.0321/.0827/.1243 rounds3.2/8.3/12.4%; mean accuracies trace. Three-seed means only.'),
      ('E6b','smallnet_e6b.txt','UNVERIFIABLE','Five-arm table and central oracle trace; no per-seed arrays. Baselines here lack later tuned momentum.'),
      ('E7','check_identities.txt checks7–10','CORRECT-BUT-IMPRECISE','Bounds/KKT independently rederived; original max residuals and selected random ratios are not theorem proofs.'),
      ('E8','smallnet_e6b_ablation.txt','UNVERIFIABLE','.327/.298 worst and2.004/2.038 CE trace; c-factor inactive is supported by code/logs, but seed statistics cannot be recalculated.'),
      ('E9','check_identities.txt checks11–12','CORRECT-BUT-IMPRECISE','Excess risk and L1 bounds independently rederived; proof sketch is correctly not claimed checked in this entry.'),
      ('E10','toy_sim_v4_departure.txt; smallnet_e10_departure.txt','UNVERIFIABLE','Departure toy and smallnet summaries exist; retained aggregates cannot independently verify every SD/win.'),
      ('E11','smallnet_e11_exit_summary.txt','UNVERIFIABLE','.282 plain and.286 curvature/exit c4 accuracies trace. No per-seed values; diagonalness is not a necessary condition for exact curvature transport.'),
      ('E12','smallnet_e12_hetero.txt; toy_sim_v5_hetero.txt','UNVERIFIABLE','Heteroscedastic trade-offs trace to aggregate text; no independent seed-level reduction possible.'),
      ('E13','smallnet_e13_function_space.txt','UNVERIFIABLE','.387 c4 and other-client cost trace; no independent seed-level reduction possible.'),
      ('E14','plan_e14_S2.txt; plan_e14_S1.txt; plan_e14_REV.txt','UNVERIFIABLE','A1–A5/CHORUS3-seed summaries trace; .365→.300 REV worst change is a text-level comparison.'),
      ('E15','adam_e15_diag.txt; adam_e15_fed_lr01.txt; adam_e15_fed_lr003.txt','UNVERIFIABLE','Local-Adam diagnostic summaries are archived, but not seed-level evaluation records.'),
      ('E16','ffa_e16.txt','UNVERIFIABLE','.484 FFA-grad versus.480 FedIT at tau50 traces to rounded summary; no general accuracy guarantee follows.'),
      ('E17','server_adam_e17.json','CORRECT-BUT-IMPRECISE','Independent aggregates and pair differences in later_baseline_pairs.json; compare correct target/configuration and retain exploratory status.'),
      ('E18','server_mom_e18.json','CORRECT-BUT-IMPRECISE','Independent reductions confirm stronger momentum baselines; exact table reconstructed in aggregate/pair artifacts.'),
      ('E19','e19_OL.json','CORRECT-BUT-IMPRECISE','Independent per-world/per-arm aggregates and paired differences in recomputed_pairs.json; outage/departure scope only.')]
    lines+=[tab(['Experiment','Retained source under code/results','Verdict','Evidence limit'],historical),'',
      'UNVERIFIABLE here does not mean the displayed number is contradicted: it means a rounded aggregate cannot meet the requested independent per-seed recomputation standard. Historical txt files were read, their printed values traced, and their absence of seed-level outputs recorded. “Earlier runs reproduce bit for bit” is not established by this audit.','',
      '## Exhaustive numerical source-line and scoreboard inventory','',
      'numbers_line_inventory.json/csv retains every nonempty line containing a numeric token in the requested SUBMISSION sections1,3,5.1–5.7,6 and the WORKLOG scoreboard, plus the detailedC23–C31 rows. Each row includes exact source line number/text, all numeric tokens, a verdict, evidence pointer and proposed replacement or uncertainty note. Section identifiers, arm names and seed ranges are retained rather than silently discarded. Rows are grouped claims, not independent hypotheses. Their counts must not be added to the main ledger counts, because they duplicate the same evidence.','']
    ledger={r['id']:r for r in b.LEDGER}
    cids={1:'A02-P1',2:'A02-T2',3:'A02-C2b',4:'A03-C3.4',5:'A03-C3.3',6:'A03-T3.1',10:'A03-L5.1',13:'A04-T4',14:'A04-T3ab',15:'A04-T5',23:'A07-C7.1a',24:'A07-T7.2',25:'A07-P7.4',26:'A07-P7.3',27:'N-K6',28:'N-C2',29:'N-C1',31:'N-Knegative',32:'N-C2',33:'P-prereg',34:'A07-T7.1prime',35:'A07-P7.4',36:'A07-P7.5-interpretation',37:'N-R4',38:'N-K13',39:'N-WP2',40:'N-WP2',41:'N-WP2',42:'N-WP2',43:'N-WP3',44:'N-slack',45:'N-R4',46:'N-C3',47:'N-LM1',48:'N-LM1',49:'N-LM1'}
    inv=[]
    for filename in ['SUBMISSION.md','WORKLOG.md']:
        section='';in_score=False
        for lineno,line in enumerate((ROOT/filename).read_text(encoding='utf-8').splitlines(),1):
            if filename=='SUBMISSION.md':
                m=re.match(r'#{2,3}\s+(\d+(?:\.\d+)?)\b',line)
                if m:section=m[1]
                include=section in ['1','3','5.1','5.2','5.3','5.4','5.5','5.6','5.7','6']
                cid={'1':'A07-C7.1a','3':'N-WP2','5.1':'N-C2','5.2':'N-WP2','5.3':'N-WP2','5.4':'N-WP2','5.5':'N-WP3','5.6':'N-slack','5.7':'N-C3','6':'N-WP2'}.get(section)
                if '0.503 vs' in line:cid='N-gap'
                if 'unique weak device' in line:cid='N-WP3-client'
                if '49k' in line:cid='D-payload'
                if 'checkpoint' in line.lower() and section=='1':cid='D-ckpt'
                if '0.11' in line and section=='1':cid='N-C2'
                if 'power' in line or '62 %' in line:cid='P-prereg'
                if section=='6' and line.startswith('|'):
                    nm=re.match(r'\|\s*(\d+)\s*\|',line)
                    if nm:cid={1:'A03-L1.1',2:'A02-C2d',3:'A07-T7.1',4:'A07-T7.1prime',5:'A07-T7.2',6:'A07-P7.4',7:'A07-P7.5-interpretation',8:'N-slack',9:'N-C2',10:'D-cost',11:'N-WP2',12:'N-WP2',13:'N-WP2',14:'N-WP3',15:'N-R4',16:'N-E17E19',17:'N-K13',18:'N-stale',19:'D-ckpt'}[int(nm[1])]
            else:
                m=re.match(r'\|\s*C(\d+)([^|]*)\|',line)
                include=bool(m) and (lineno<64 or 600<=lineno<=620)
                if not include:continue
                num=int(m[1]);section='scoreboard C'+m[1]+m[2].strip()
                cid=cids.get(num,'N-E17E19' if num in [17,20,21,22,30] else 'N-E1E16')
                if num==28 and '′' not in m[2]:cid='N-C1'
            if not include:continue
            tokens=re.findall(r'(?<![A-Za-z])[-+−]?\d+(?:\.\d+)?(?:e[-+]?\d+)?',line,re.I)
            if not tokens:continue
            r=ledger[cid]
            # The verdict here follows the contextual claim, not number-token coincidence.
            inv.append(dict(source=filename,line=lineno,section=section,text=line,numeric_tokens=tokens,claim_id=cid,verdict=r['verdict'],evidence=r['evidence'],correction=r['corrected_statement'] or 'No correction to the audited identity/recomputed quantity; retain its stated scope.'))
    dump('numbers_line_inventory.json',inv)
    with (OUT/'numbers_line_inventory.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=inv[0]);w.writeheader();w.writerows(inv)
    lines+=[tab(['Source:line','Section','Claim ID','Verdict','Text'],[(f"{r['source']}:{r['line']}",r['section'],r['claim_id'],r['verdict'],r['text']) for r in inv])]
    write('03_numbers_trace.md','\n'.join(lines))
    return inv

def checks_audit():
    rows=[
      ('identities[1]','One random factor-covariance identity','Can fail if expansion/code wrong; common source expression is not an accuracy test. No assertion/exit failure.'),
      ('identities[2]','Enumerates participation masks for an epoch-proportional example','Can fail arithmetic; does not validate actual testbed tau proportional to data or a finite-step convergence theorem.'),
      ('identities[3]','Compares two coded weight formulas','Can detect inconsistent algebra; cannot authenticate Donahue–Kleinberg scope or inherited game stability.'),
      ('identities[4]','Limit of one variance at fixed hyperparameters','Can test the conditional ceiling; does not cover K1,estimated tau or manipulation.'),
      ('identities[5]','Gaussian MC, selected naive/fixed/EB linear estimators','Can fail Gaussian risk arithmetic; comparing three estimators cannot prove all-estimator optimality or non-Gaussian bounds.'),
      ('identities[6]','Scalar Riccati fixed-point recursion','Can test stationary scalar filtering; does not calibrate real memory drift.'),
      ('identities[7]','Rearrangement of omega into factorized influence','Can fail algebra; uses the same weights and fixed variance assumptions.'),
      ('identities[8]','Independent constrained quadratic solve versus omega','Useful fixed-linear KKT test; does not prove adaptive nonlinear MMSE.'),
      ('identities[9]','Random one-variance perturbation weight norm','Can fail the weight bound; does not exercise every term of the full aggregate/dropout/training claim.'),
      ('identities[10]','One chi-squared coefficient calculation','Arithmetic diagnostic, not a measured asymptotic loss floor.'),
      ('identities[11]','Quadratic excess-risk identity on random coefficients','Useful algebra check; same assumed risk model on both sides.'),
      ('identities[12]','L1 bound over random cases','Can find violations but cannot prove every pi/variance edge case.'),
      ('coverage[1a]','Gaussian MC static floor','Can fail formula but the Gaussian model is built into simulation. Prior mu~N(0,1000²) is not literally flat; cancellation avoids testing prior scope.'),
      ('coverage[1b]','Gaussian renormalized-coverage MSE plus2000 closed-form inequality cases','Can test its static covariance formula and sum normalized weights squared>=1/n; deliberately avoids every case degenerating to n=1. Does not test adaptive trajectory information.'),
      ('coverage[1c]','One hand-selected noisier estimator','A selected comparator cannot establish a lower bound over all rules.'),
      ('coverage[2a]','Rank3 latent source with6-dimensional top','Top observations fully identify latent offsets, so oracle residual near1e-17 is degenerate; excellent relative figures do not establish generic predictability.'),
      ('coverage[2b]','200 perturbed linear maps','Can find a better tested linear map if formula wrong; no search over nonlinear/history rules.'),
      ('coverage[2c]','Finite sample ridge curves under the synthetic covariance','Descriptive simulation; not a formal finite-n guarantee for real gradients.'),
      ('coverage[3]','EMA noise plus a fixed floor added by construction','Tests the crossover of that imposed bias–variance model; PASS tests switch sign, not every displayed relative error.'),
      ('coverage[4a]','Stationary heavy-ball simulation','Useful Gaussian/quadratic variance check;3% tolerance, not a general training theorem.'),
      ('coverage[4b]','Checks fixed-effective-step horizons are<=20','Fails to test the verbal non-increase claim:19→19.95 passes despite increasing.'),
      ('coverage[4c]','Same-curvature stationary bias/noise crossover','Useful proxy test; shared modeling assumptions, not LoRA cost or transient training.'),
      ('coverage[5a]','Gaussian regression MC with5% tolerance','Finite test cases avoid actual interpolation n=r-1,r,r+1; infinite branch is automatically accepted. Heavy tails make Monte Carlo near the peak delicate.'),
      ('coverage[5b]','Two algebraically equivalent scalar inequalities','Tautological threshold check; skipped n<r+2 cases still inflate the nominal case count. Does not test an empirical ridge cross-validation guard.'),
      ('coverage[6]','Three chosen finite-feature predictor families','The oracle row is accepted unconditionally; tested estimators only need MC>=.99floor. No test of every measurable rule, intermediate observed blocks, unknown means or adaptive histories.')]
    text=['# Audit of the repository checks','',
      'The original check scripts were read but not executed because they write outside AUDIT. Independent audit scripts supply the new calculations. Verdict for every row below: **CORRECT-BUT-IMPRECISE** as a limited numerical check; using PASS as proof of the larger claim is **UNSUPPORTED**. The heavy-ball interpretation is separately **WRONG** in A07-P7.5-interpretation.','',tab(['Check','What it actually tests','Failure power and limits'],rows),'',
      'check_identities.py prints numerical results without assertions or a failing exit status, so a completed command does not imply that all printed comparisons passed. check_07_coverage.py computes explicit PASS/FAIL comparisons, but its main routine does not propagate them into a failing process status either. Many checks build the theoretical model into the simulation. Model-based Monte Carlo is useful for algebra and is not evidence that actual federated gradients satisfy that model.','',
      'Exact replacement for each check’s claim of universal verification: “This check tests the specified finite numerical example/model only. It does not verify the assumptions in real training or prove the universal statement; see the independent audit ledger for scope and counterexamples.”']
    write('07_checks_audit.md','\n'.join(text))
    return rows

def summary_and_corrections(inv,checks):
    counts=Counter(r['verdict'] for r in b.LEDGER);severities=Counter(r['severity'] or 'none' for r in b.LEDGER)
    tops=[
      ('A07-C7.1a','Adaptive history defeats the claimed universal training floor','07 Cor7.1a; SUBMISSION1/4: a smooth Gaussian quadratic example recovers the missing lower target exactly from lower-report history.'),
      ('A07-T7.1','Covariance assumptions do not imply the any-estimator coverage bound','07 Thm7.1: an unbiased equivariant skewed-location estimator has risk.0425 below the claimed.05; flat prior needs a conditional-risk interpretation.'),
      ('A07-T7.1prime','The all-rules theorem omits observed intermediate blocks','07 Thm7.1′: conditioning on all actual observations yields smaller risk.005 than the claimed.2525 in an SPD Gaussian example.'),
      ('A07-P7.5-interpretation','Heavy-ball qualitative correction is false','07 Prop7.5: at fixed effective step R increases with beta, although by less than one for nonnegative beta.'),
      ('D-cost','Equal implemented FLOPs are not demonstrated','algorithm_spec5/AppendixA: ideal cost proxies omit material dense-gradient/diagnostic work; LM ratios.583/.704/.750 apply to different scopes.'),
      ('D-ckpt','C3 does not execute checkpointing','SUBMISSION5.7: it evaluates a reduced-step allocation, with no activation-memory or checkpoint-runtime measurement.'),
      ('A04-T5','Convergence sketch does not cover current-report plug-in memory weights','04 Thm5: martingale/predictability and drift assumptions are not established for the implementation.'),
      ('N-LM1','LM1 WIN is internally consistent but its mean gain is uncertain','WORKLOG C48: -.03708±.17465,9/10; two-sidedt p=.51883 and bootstrap interval crosses zero. Strong/worst domains worsen.'),
      ('D-payload','Payload and a few reported numerical statements are wrong','GPT-2 requires61,440→368,640 B floats; SUBMISSION3 gaps are about.20 not.22; WP3 fixed-client improvement is not universal.'),
      ('N-E1E16','Historical experiments lack enough raw data for complete independent reproduction','E2–E4 diagnostics lack separate artifacts; most E5–E16 retain rounded aggregates only. Historical preregistration timing is unauthenticated.')]
    text=['# Independent audit — completed inventory, with explicit unresolved items','',
      '**The headline does not survive as written.** A static Gaussian conditional-prediction floor and a stationary bias–variance crossover survive after narrowing their assumptions. The claim that no aggregation rule or adaptive server optimizer can remove the training floor is false as stated. Stored C2/WP2 gains reproduce, but actual equal-compute and checkpointed-device feasibility are not established.','',
      f'The main claim ledger has **{len(b.LEDGER)} entries**. Counts below refer only to01_math_ledger.md/ledger.json, including mathematical, empirical, design/protocol and named literature claims. Source-line and bibliography inventories repeat or expand evidence and have separate counts; they are not additional independent findings.','',
      tab(['Verdict','Count'],[(k,counts[k]) for k in ['CORRECT','CORRECT-BUT-IMPRECISE','OVERSTATED','WRONG','UNSUPPORTED','UNVERIFIABLE']]),'',tab(['Severity','Count'],[(k,severities[k]) for k in ['S1','S2','S3','none']]),'',
      f'Additional inventories: {len(inv)} numerical/scoreboard source lines, {len(read("bibliography_inventory.json"))} bibliography entries, {len(checks)} original check components and {len(read("assumptions_register.json"))} assumption rows. Bibliography metadata verdict counts: {dict(Counter(r["verdict"] for r in read("bibliography_inventory.json")))}. Most bibliography entries were inventoried but not independently checked in this lower-priority pass. Every row has an explicit verdict/status or an identified evidence limit. “Completed” means the audit inventory is adjudicated; it does not mean every original claim is verified.','',
      '## Ten most serious findings','',tab(['Claim ID','Finding','Location and evidence'],tops),'',
      '## What survives','',
      'The factor cross-covariance identity; fixed-basis matrix aggregation; the first-order participation/work weighting calculation; fixed-linear EB/KKT/excess-risk identities; the delegated-mass bound; Gaussian conditional prediction with correct information sets; the correctly scoped minimum-norm regression risk; the stable scalar heavy-ball variance formula; and the plan’s worked cap arithmetic. The exact scope and independent derivation/test are in each ledger entry.','',
      'The principal stored results reproduce: C2 pooled mean-.10683861, sampleSD.05806929,20/20, one-sidedt p=5.506e-8; WP2b S2-.16378677,10/10; WP3 correlations.942857/.809524 and slope51.5759/intercept-.0181876; C3 loss reductions and its specified H9 label; R4 schedule weights about.82→.30; LM1 X-.03708134±.17465240,9/10, two-sidedp=.518826. These support measured performance on those configurations, not the universal theorem or measured equal FLOPs.','',
      '## What must be reworded or dropped','',
      'Drop the universal sequential floor, the incomplete all-observation floor, the claim that fixed-effective-step momentum does not increase the horizon, and claims that C3 measured memory feasibility. Replace MMSE claims under moments alone with fixed-linear unbiased scope, and use a proper conditional Gaussian posterior interpretation for the flat prior. Treat loss slack as finite refit evidence and directional alignment, not a verified fixed-point identity. The no-large-model statements are stale.','',
      'Correct GPT-2 payloads, the.22 gaps, the WP3 unique-client sentence and the reversed Delta heading. Keep LM1’s recorded WIN label only with its exact rule and uncertainty. Keep C1 as a miss; its post-hoc power diagnosis is not confirmation. Proposed exact wording is in corrections.md; no source edits were made.','',
      '## Untested assumptions and unresolved evidence','',
      'Real gradients have not been shown iid Gaussian with common covariance, independent measurement noise, stationary offsets, known covariance, low-rank Gaussian predictors, or the required smoothness/PL and predictable-weight conditions. The synthetic teachers intentionally differ by identity. Real-device compute, checkpointed memory, hard-crash partial recovery, deployment through Flower, and general no-accuracy-loss for the shared SVD basis remain untested.','',
      'Raw seed-level E2–E16 replication is incomplete because the required data are missing or only rounded summaries remain. No experiments were retrained. Historical preregistration timing cannot be authenticated from the snapshot. H/S1 LM confirmatory training is not completed in the retained evaluation files. Several bibliography metadata entries and lower-priority novelty leads remain explicitly UNVERIFIABLE; DepthFL’s accepted-forum page encountered a browser challenge. No exhaustive literature-priority conclusion is warranted.','',
      '## Read and reproduce','',
      'Start with01_math_ledger.md for proofs/counterexamples,03_numbers_trace.md for values and source lines,04_stats_recompute.md for uncertainty and protocol, and corrections.md for replacements.05_design_numbers.md and06_literature_claims.md cover system and citation claims;07_checks_audit.md explains why the original PASS tags are insufficient.','',
      'Run the scripts listed in scripts/README.md. They write only under AUDIT and import no repository training/check module. source_manifest.json records SHA256 for172 original files; final_integrity.json records the final comparison. No existing source or result file was modified. A separate AUDIT.zip appeared outside AUDIT after the initial snapshot; no audit script creates or updates that archive, and it was left untouched. It is not the canonical current report.']
    write('00_summary.md','\n'.join(text))
    corr=(OUT/'corrections.md').read_text(encoding='utf-8')
    corr+='\n## SUBMISSION.md — additional exact replacements\n\n### Section8 departure observation set\n\nAfter a client leaves, that client belongs to Out_b for every block b. Other still-observed clients do not thereby become members of Out_b. Historical information about the departed client requires a sequential model beyond the fixed-parameter theorem.\n\n### Section5 introduction — tuning fairness\n\nThe proposed arm and FedNova baseline use matched server-optimizer grids on held-out tuning seeds. Other reference arms use method-specific grids: CHORUS omits Adam after an earlier negative result, FedAdam uses its Adam grid, and naive FedAvg is untuned. Local learning rates and round budgets are fixed.\n\n### Section9 — historical reproducibility\n\nThe retained JSON/JSONL results support independent reduction of the later experiments. Many earlier experiments retain only rounded aggregate text; complete seed-level reproduction of those historical summaries is not established by the archived outputs.\n'
    corr+='\n## Numerical-line replacements\n\nFor each non-CORRECT numerical source line, numbers_line_inventory.json/csv gives the exact source location, governing claim ID and replacement text. Repeated references to one claim share its scoped replacement above; do not replace unrelated metrics in the same paragraph. The table in03_numbers_trace.md gives exact corrected numerical quantities.\n'
    corr+='\n## Original check scripts — reporting text only\n\nFor each of the25 check components listed in07_checks_audit.md, replace any implication of universal verification with: “This check tests the specified finite numerical example/model only. It does not verify the assumptions in real training or prove the universal statement; see the independent audit ledger for scope and counterexamples.”\n'
    corr+='\n## 01_research/references.bib — unresolved entries\n\nThese annotations propose verification status rather than fabricated publication details. Do not change a year or venue to a guessed value.\n'
    for r in read('bibliography_inventory.json'):
        if r['verdict']!='CORRECT':corr+='\n- '+r['correction']+'\n'
    corr+='\n## 01_research/sweep/NOVELTY.md — additional unresolved comparisons\n\nReplace the unverified exact-equivalence and no-prior-work conclusions with: “The additional named works are related-work leads whose exact metadata and mechanism equivalence remain unverified here. No exact match was identified in the inspected primary sources, but this is not an exhaustive priority clearance. The validated contribution must be stated within the corrected static Gaussian model and the demonstrated experimental scope.”\n'
    write('corrections.md',corr)
    dump('audit_counts.json',dict(main_ledger_entries=len(b.LEDGER),verdicts=dict(counts),severities=dict(severities),numerical_source_lines=len(inv),bibliography_entries=len(read('bibliography_inventory.json')),bibliography_verdicts=dict(Counter(r['verdict'] for r in read('bibliography_inventory.json'))),check_components=len(checks),assumptions=len(read('assumptions_register.json'))))

def final_validation():
    import hashlib
    baseline=read('source_manifest.json')
    current={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.rglob('*') if p.is_file() and 'AUDIT' not in p.relative_to(ROOT).parts and '.git' not in p.parts}
    changed=[p for p,h in baseline.items() if current.get(p)!=h];added=sorted(set(current)-set(baseline))
    required=['00_summary.md','01_math_ledger.md','02_assumptions_register.md','03_numbers_trace.md','04_stats_recompute.md','05_design_numbers.md','06_literature_claims.md','corrections.md','ledger.json']
    missing=[p for p in required if not (OUT/p).exists()]
    bad=[r['id'] for r in b.LEDGER if r['verdict']!='CORRECT' and not r['corrected_statement']]
    result=dict(original_files=len(baseline),changed_or_missing=changed,added_outside_AUDIT=added,addition_note='AUDIT.zip appeared after the initial snapshot; no audit script creates it and it was left untouched. Additions are reported separately from original-file integrity.',missing_deliverables=missing,missing_corrections=bad,ledger_ids_unique=len({r['id'] for r in b.LEDGER})==len(b.LEDGER))
    dump('final_integrity.json',result)
    assert not changed and not missing and not bad and result['ledger_ids_unique'],result
    print(json.dumps({'integrity':result,'counts':read('audit_counts.json')},indent=2))

def main():
    b.mathematics();b.empirical_and_design();b.assumptions_report()
    literature();extra_reductions();protocol_checks();stats_report();design_report()
    inv=numerical_trace();checks=checks_audit()
    b.write_ledger();summary_and_corrections(inv,checks)
    write('scripts/README.md','''# Audit reproduction

Requires Python3, numpy, scipy, sympy. Scripts also search AUDIT/_deps for the locally installed scipy/sympy packages. No training or project check module is imported. Every script writes only under AUDIT.

Run from any directory, in this order (paths shown relative to repository root):

```text
python AUDIT/scripts/inspect_data.py
python AUDIT/scripts/coverage_floor_counterexample.py
python AUDIT/scripts/math_and_design_checks.py
python AUDIT/scripts/recompute_results.py
python AUDIT/scripts/finish_audit.py
```

build_audit_reports.py is the report/ledger construction module used by finish_audit.py; it can also print its core claim counts when run directly. Running finish_audit.py last regenerates the complete deliverables.

Windows runtime used in this audit:
C:\\Users\\TARUN\\.cache\\codex-runtimes\\codex-primary-runtime\\dependencies\\python\\python.exe

Primary outputs: coverage_floor_counterexample_output.json; math_design_output.json; additional_checks.json; recomputed_aggregates/pairs.json and.csv; later_baseline_pairs.json; stats_output.json; wp3_recomputed.json; slack_recomputed.json; lm_checks.json; seed_inventory.json; numbers_line_inventory.json/csv; bibliography_inventory.json/csv; ledger.json; audit_counts.json; final_integrity.json.

The source manifest is a read-only-integrity baseline, not an authentication of historical training execution. Do not regenerate it after source changes if you want to preserve that baseline.
''')
    final_validation()

if __name__=='__main__':main()
