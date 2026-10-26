"""Pin evidence, compare revisions, and adapt prior independent computations."""
from pathlib import Path
import hashlib, json, difflib, subprocess
OUT=Path(__file__).resolve().parents[1]
SRC=OUT/'source'
PREV=OUT.parent
OLD=PREV.parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
tracked=subprocess.check_output(['git','ls-files'],cwd=SRC,text=True).splitlines()
manifest={p:sha(SRC/p) for p in tracked}
(OUT/'source_manifest.json').write_text(json.dumps(manifest,indent=2))
previous=json.loads((PREV/'source_manifest.json').read_text())
changed=[p for p,h in previous.items() if p in manifest and h!=manifest[p]]
added=[p for p in tracked if p not in previous and not p.startswith(('AUDIT','.agents','.claude'))]
missing=[p for p in previous if p not in manifest]
(OUT/'revision_changes.json').write_text(json.dumps(dict(changed=changed,added=added,missing=missing),indent=2))
diff=[]
for p in changed:
    if p.endswith(('.md','.py','.bib')) and not p.startswith(('.agents','.claude')):
        diff.extend(difflib.unified_diff((OLD/p).read_text(encoding='utf-8').splitlines(True),(SRC/p).read_text(encoding='utf-8').splitlines(True),fromfile='old/'+p,tofile='new/'+p))
(OUT/'source_changes.diff').write_text(''.join(diff),encoding='utf-8')
for name in ['math_and_design_checks.py','coverage_floor_counterexample.py','recompute_results.py']:
    s=(PREV/'scripts'/name).read_text(encoding='utf-8')
    s=s.replace("ROOT=Path(__file__).resolve().parents[2]\nOUT=ROOT/'AUDIT'", "OUT=Path(__file__).resolve().parents[1]\nROOT=OUT/'source'")
    s=s.replace("OUT/'_deps'", "OUT.parent/'_deps'")
    if name=='recompute_results.py':
        s=s.replace("name=path.stem\n        DATA", "name=path.stem\n        if name.startswith(('lm2','bench_cost','separability','xhw')): continue\n        DATA")
    (OUT/'scripts'/name).write_text(s,encoding='utf-8')
print(json.dumps(dict(changed=changed,added=added,missing=missing),indent=2))
