"""Rerun the first audit's independent protocol reductions on the new checkout.

Extracts only the two pure reduction functions from our own earlier audit script,
not from repository training/analysis code. Outputs remain under this recheck.
"""
from pathlib import Path
from collections import defaultdict
import ast,json,sys,re
OUT=Path(__file__).resolve().parents[1];ROOT=OUT/'source'
sys.path.insert(0,str(OUT.parent/'_deps'))
import numpy as np
from scipy import stats
def read(name):return json.loads((OUT/name).read_text(encoding='utf-8'))
def dump(name,obj):(OUT/name).write_text(json.dumps(obj,indent=2),encoding='utf-8')
src=(OUT.parent/'scripts/finish_audit.py').read_text(encoding='utf-8')
for node in ast.parse(src).body:
    if isinstance(node,ast.FunctionDef) and node.name in ['extra_reductions','protocol_checks']:
        exec(compile(ast.Module(body=[node],type_ignores=[]),'previous_independent_'+node.name,'exec'))
extra_reductions()
rules=protocol_checks()
tokens=sorted(set(re.findall(r'\b(?:H\d+(?:[-\w′]*)?|P[1-4]|Q[12]|G[1-5]|M[1-7])\b',(ROOT/'WORKLOG.md').read_text(encoding='utf-8'))))
dump('hypothesis_inventory.json',dict(named_tokens=tokens,count=len(tokens),caution='Lower bound on recognizable criteria, not an exhaustive prespecified project-wide family.'))
for k,v in rules.items():print(k,v.get('passes'))
print('Later baseline pairs',len(read('later_baseline_pairs.json')),'recognized criteria',len(tokens))
