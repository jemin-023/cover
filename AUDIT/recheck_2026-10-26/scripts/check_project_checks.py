"""Run the supplied checks with their output redirected exclusively into this audit."""
from pathlib import Path
import subprocess,sys,json
O=Path(__file__).resolve().parents[1];S=O/'source'
(O/'scripts/results').mkdir(exist_ok=True)
results=[]
for name in ['check_identities.py','check_07_coverage.py']:
    source=(S/'code'/name).read_text(encoding='utf-8')
    # The coverage script writes its own report; isolated copy keeps its output under AUDIT.
    p=O/'scripts'/('supplied_'+name)
    p.write_text(source,encoding='utf-8')
    run=subprocess.run([sys.executable,'-B',str(p)],cwd=O,capture_output=True,text=True,encoding='utf-8',errors='replace')
    (O/(name+'.log')).write_text(run.stdout+'\n'+run.stderr,encoding='utf-8')
    results.append(dict(check=name,exit_code=run.returncode,passed='all checks PASS' in run.stdout,output=name+'.log'))
    print(results[-1],flush=True)
(O/'project_checks.json').write_text(json.dumps(results,indent=2))
