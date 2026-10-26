"""Read-only validation of sources, deliverables, counts and independent outputs."""
from pathlib import Path
import json, hashlib, subprocess, collections, re, ast
O=Path(__file__).resolve().parents[1];S=O/'source';P=O.parent;OLD=P.parent
def load(p):return json.loads(p.read_text(encoding='utf-8'),parse_constant=lambda c: (_ for _ in ()).throw(ValueError('nonfinite JSON '+c)))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=load(O/'source_manifest.json');oldbase=load(P/'source_manifest.json')
bad=[p for p,h in base.items() if not (S/p).is_file() or sha(S/p)!=h]
oldbad=[p for p,h in oldbase.items() if not (OLD/p).is_file() or sha(OLD/p)!=h]
status=subprocess.check_output(['git','status','--porcelain','--untracked-files=all'],cwd=S,text=True)
assert not bad,(bad,'cloned source changed');assert not oldbad,(oldbad,'original source changed');assert not status,status
required=['00_summary.md','01_math_ledger.md','02_assumptions_register.md','03_numbers_trace.md','04_stats_recompute.md','05_design_numbers.md','06_literature_claims.md','07_checks_audit.md','fix_status.md','corrections.md','ledger.json','audit_counts.json','new_results.json','new_theory_output.json','project_checks.json','numbers_line_inventory.csv','bibliography_inventory.csv','provenance.json','later_baseline_pairs.json','protocol_rule_checks.json']
assert all((O/x).is_file() and (O/x).stat().st_size>0 for x in required)
L=load(O/'ledger.json');ids=[x['id'] for x in L];oldids={x['id'] for x in load(P/'ledger.json')}
assert len(ids)==len(set(ids)) and oldids<=set(ids)
V={'CORRECT','CORRECT-BUT-IMPRECISE','OVERSTATED','WRONG','UNSUPPORTED','UNVERIFIABLE'}
cor=(O/'corrections.md').read_text(encoding='utf-8');ledger=(O/'01_math_ledger.md').read_text(encoding='utf-8')
for r in L:
    assert r['verdict'] in V and r['severity'] in [None,'S1','S2','S3']
    assert all(r[x] for x in ['claim','location','evidence','algebra','assumptions','transfer','adversarial_test'])
    assert f"## {r['id']} —" in ledger
    if r['verdict']!='CORRECT': assert r['corrected_statement'] and f"### {r['id']} (" in cor,r['id']
counts=load(O/'audit_counts.json');assert dict(collections.Counter(r['verdict'] for r in L))==counts['verdict'];assert len(L)==counts['total']
A=load(O/'assumptions_register.json');assert len(A)>=43
assert all(r[2] in ['STATED','IMPLICIT'] and r[3] in ['HOLDS','UNTESTED','VIOLATED IN THE TESTBED'] for r in A)
inv=load(O/'numbers_line_inventory.json');sections={r['section'] for r in inv}
assert {'1','3','6',*[f'5.{i}' for i in range(1,12)]}<=sections
for r in inv:
    assert r['claim_id'] in ids
    assert (S/r['source']).read_text(encoding='utf-8').splitlines()[r['line']-1]==r['text']
assert len(load(O/'bibliography_inventory.json'))==71
N=load(O/'new_results.json');assert N['criteria']==dict(M1=True,M2=True,M3=True,M4=False,M5=False,M6=False,M7=True)
assert max(r['max_error'] for r in N['reduction_errors'])==0
assert N['blowups']['lm2s/X/COVER-clip']==[75]
assert abs(N['pairs']['lm2e/S1/COVER-clip-FedNova/xent']['mean']-.02170329178937771)<1e-12
checks=load(O/'project_checks.json');assert all(r['exit_code']==0 and r['passed'] for r in checks)
syntax=[]
for p in (O/'scripts').glob('*.py'):ast.parse(p.read_text(encoding='utf-8'));syntax.append(p.name)
normalized=[]
for p in base:
    if (OLD/p).is_file() and p.endswith(('.md','.py','.json','.jsonl','.txt','.bib','.sh')):
        if (S/p).read_text(encoding='utf-8')!=(OLD/p).read_text(encoding='utf-8'):normalized.append(p)
out=dict(head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=S,text=True).strip(),cloned_tracked_files_checked=len(base),cloned_source_changes=bad,original_source_files_checked=len(oldbase),original_source_changes=oldbad,git_status_porcelain=status,required_deliverables=len(required),ledger_entries=len(L),original_ids_retained=len(oldids),numeric_source_lines=len(inv),assumptions=len(A),bibliography_entries=71,script_syntax_checked=syntax,project_checks=checks,independent_LM_metrics_exact=True,normalized_content_changed_paths=normalized)
(O/'final_integrity.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k!='normalized_content_changed_paths'},indent=2))
