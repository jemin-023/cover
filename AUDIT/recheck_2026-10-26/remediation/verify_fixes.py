"""CPU-only post-fix verification; writes results here, preserves original audit outputs.

Run: python verify_fixes.py
Requires numpy, scipy, sympy (uses the original audit's _deps when present).
"""
from pathlib import Path
import ast, hashlib, importlib.util, json, os, subprocess, sys

HERE=Path(__file__).resolve().parent
AUDIT=HERE.parent
SRC=AUDIT.parents[1]
BASELINE='5bbb1ae2357adb14e6724356566a4c43f96995ca'
RESULT=HERE/'results'
RESULT.mkdir(exist_ok=True)
(RESULT/'scripts').mkdir(exist_ok=True)
DEPS=SRC/'AUDIT (2)/AUDIT/_deps'
sys.path.insert(0,str(DEPS))
env=dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONDONTWRITEBYTECODE='1',
         PYTHONPATH=os.pathsep.join(filter(None, [str(DEPS), os.environ.get('PYTHONPATH', '')])))
runs=[]

def run(name, command, cwd=RESULT):
    r=subprocess.run(command,cwd=cwd,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace')
    (RESULT/(name+'.log')).write_text((r.stdout+'\n'+r.stderr).rstrip()+'\n',encoding='utf-8')
    runs.append(dict(name=name,exit_code=r.returncode,log=name+'.log'))
    print(json.dumps(runs[-1]),flush=True)
    assert r.returncode==0, f'{name} failed: see log'
    return r.stdout

if '--review-only' in sys.argv:
    previous=json.loads((HERE/'verification.json').read_text(encoding='utf-8'))
    assert previous['status']=='PASS'
    runs.extend(r for r in previous['checks'] if r['name'].endswith('.py'))
for name in ([] if '--review-only' in sys.argv else ['math_and_design_checks.py','new_theory_checks.py','recompute_results.py','recheck_new_results.py','check_project_checks.py']):
    text=(AUDIT/'scripts'/name).read_text(encoding='utf-8')
    text=text.replace("OUT/'source'",repr(SRC)).replace("O/'source'",repr(SRC))
    # repr(Path) is WindowsPath(...), so use portable Path literals.
    text=text.replace(repr(SRC), 'Path('+repr(str(SRC))+')')
    text=text.replace("OUT.parent/'_deps'", 'Path('+repr(str(DEPS))+')')
    p=RESULT/'scripts'/name
    p.write_text(text,encoding='utf-8')
    run(name,[sys.executable,'-B',str(p)])

analyzer_output=run('analyze_lm2',[sys.executable,'-B',str(SRC/'code/lm/analyze_lm2.py')])
project_checks=json.loads((RESULT/'project_checks.json').read_text(encoding='utf-8'))
assert len(project_checks)==2 and all(r['exit_code']==0 and r['passed'] for r in project_checks)
assert "reach sketch blow-ups in 10 runs: [('X', 75)]" in analyzer_output
assert "checkpointed blow-ups in 10 runs: [('X', 73), ('X', 75), ('X', 79)]" in analyzer_output
assert 'VERDICT: WIN in X only' in analyzer_output

# Regression: a recovery remains a threshold crossing; equality is not a crossing.
sys.path.insert(0,str(SRC/'code/lm'))
spec=importlib.util.spec_from_file_location('lm2_analysis_under_test',SRC/'code/lm/analyze_lm2.py')
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
toy={('X','candidate',70):dict(ok=True,base_pc=[3.,3.],hist=[(0,[3.,3.]),(1,[4.,4.]),(2,[2.,2.])]),
     ('X','candidate',71):dict(ok=True,base_pc=[3.,3.],hist=[(0,[3.,3.]),(1,[2.,2.])]),
     ('X','candidate',72):dict(ok=False,base_pc=[3.,3.],hist=[])}
assert module.blowups(toy,'candidate',('X',))==([('X',70),('X',72)],3)

# Independently reconstruct the load-bearing corrected numbers directly from raw records.
import numpy as np
rows=[json.loads(line) for p in (SRC/'code/results/lm').glob('lm2e_w*.jsonl') for line in p.read_text().splitlines() if line.strip()]
by={(r['world'],r['arm'],r['seed']):r for r in rows}
def mean_last(r): return float(np.mean([np.mean(pc) for _,pc in r['hist'][-4:]]))
d=[mean_last(by[('S1','COVER-clip',seed)])-mean_last(by[('S1','FedNova',seed)]) for seed in range(70,80)]
assert abs(np.mean(d)-.0217032917894)<1e-10
assert sum(x<0 for x in d)==0
assert abs((1-.8**2)/4+.8**2/5-.218)<1e-14
assert abs((1-.8**2)/4-.09)<1e-14
# Stationarity alone fails: f(x)=1+cos x at x=0 has gradient 0 and slack 2.
assert np.sin(0)==0 and 1+np.cos(0)==2

ledger=json.loads((AUDIT/'ledger.json').read_text(encoding='utf-8'))
status=json.loads((HERE/'correction_status.json').read_text(encoding='utf-8'))
assert {r['id'] for r in status}=={r['id'] for r in ledger if r['verdict']!='CORRECT'}
assert len(status)==76
submission=(SRC/'SUBMISSION.md').read_text(encoding='utf-8')
theory=(SRC/'02_math/07_coverage_floor.md').read_text(encoding='utf-8')
for phrase in ['+0.021703','+0.024991','+0.023490','1/10 (seed 75','1.23']:
    assert phrase in submission,phrase
for phrase in ['any device that can run','Only a change of allocation','noise arbitrary','slack vanishes','w_k ∝ π_k ρ_k']:
    assert phrase not in theory,phrase
assert 'AΣ_tt Aᵀ/K' in theory and 'only if tr Σ_e > 0' in theory
import re
bib=(SRC/'01_research/references.bib').read_text(encoding='utf-8')
entry=re.search(r'@\w+\{yang2025fedlorasurvey,.*?(?=\n@|\Z)',bib,re.S)
assert entry and 'Zhang, Chengqi' in entry.group()
for p in [SRC/'code/lm/analyze_lm2.py',HERE/'apply_corrections.py',HERE/'verify_fixes.py']:
    ast.parse(p.read_text(encoding='utf-8'))
for log in RESULT.glob('*.log'):
    log.write_text(log.read_text(encoding='utf-8').rstrip()+'\n',encoding='utf-8')
run('git_diff_check',['git','diff','--check'],cwd=SRC)

# Raw data and every training/test Python file except the intended analysis addition must match the audited baseline commit.
tracked=subprocess.check_output(['git','ls-files'],cwd=SRC,text=True).splitlines()
unchanged=0
for name in tracked:
    if name.startswith('code/') and name!='code/lm/analyze_lm2.py':
        old=subprocess.check_output(['git','show',BASELINE+':'+name],cwd=SRC)
        now=(SRC/name).read_bytes()
        assert old.replace(b'\r\n',b'\n')==now.replace(b'\r\n',b'\n'),name
        unchanged+=1
manifest=json.loads((HERE/'changes.json').read_text(encoding='utf-8'))
for name in manifest:
    manifest[name]['after_sha256']=hashlib.sha256((SRC/name).read_bytes()).hexdigest()
(HERE/'changes.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
result=dict(status='PASS',checks=runs,corrections_accounted_for=len(status),unchanged_code_and_data_files=unchanged,
            S1_vs_unclipped=float(np.mean(d)),secondary_blowup_regression='PASS',
            limits=['No GPU training or benchmark rerun','No Flower integration','D2 raw gradients unavailable','54 bibliography entries still not independently verified','Historical audit verdicts preserved'])
(HERE/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
report='''# Post-fix verification — PASS

All 76 non-CORRECT audit findings have a correction or explicit evidence-limit disposition. The 19 originally correct findings were retained. This is a remediation count, not a claim that all original assertions are now empirically proven.

Both supplied repository check suites pass. Independent math/design and new-theory checks, legacy raw-data reductions, and LM2/benchmark/D2-summary reductions completed. The updated LM2 analyzer preserves the X-only verdict and now reports reach-sketch 1/10 and checkpointed 3/10 threshold blow-ups. A regression check confirms recovery does not erase a crossing, equality does not count, and diverged runs count.

The direct raw-history S1 comparison is +0.0217032917894 against unclipped FedNova, with 0/10 wins. The extra top-mean covariance term gives .218 versus .09 with known mean in the audited example. Stationarity without PL does not imply zero slack.

Source syntax and `git diff --check` pass. All original code and raw data other than the intended analysis-output change match the audited baseline commit; counts and individual command logs are in `verification.json` and `results/`. A before/after SHA256 manifest is in `changes.json`. No training, benchmark, preregistration rule or raw metric was changed.

Unresolved evidence remains explicit: Gaussian/iid/common-covariance and independent-oracle assumptions, PL and deployment gating are unvalidated on GPT-2; D2 gradient/fold artifacts are missing; historical timing and early results are partly unverifiable; 54 bibliography entries remain independently unverified. No GPU run or Flower integration was performed.

Run `python verify_fixes.py` to repeat the CPU-only checks. It preserves the original audit outputs. Do not rerun `apply_corrections.py` on an already patched checkout; its anchors intentionally fail if the input revision changed.
'''
(HERE/'verification.md').write_text(report,encoding='utf-8')
print(json.dumps(result,indent=2),flush=True)
