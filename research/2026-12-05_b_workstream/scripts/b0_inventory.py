"""Inventory of every GPT-2/TinyLlama result row file: rows, tags, worlds, arms, seeds, eval-mark density, keys.
Run: py -3 -I research/2026-12-05_b_workstream/scripts/b0_inventory.py <repo root>"""
import json, sys, glob, os, collections
root = sys.argv[1]
files = sorted(glob.glob(os.path.join(root, 'code/results/lm/**/*.jsonl'), recursive=True)
               + glob.glob(os.path.join(root, 'research/**/*.jsonl'), recursive=True))
for f in files:
    rows = []
    for line in open(f, encoding='utf-8'):
        line = line.strip()
        if line.startswith('{'):
            try: rows.append(json.loads(line))
            except Exception: pass
    if not rows or 'world' not in rows[0]:
        continue
    tags = collections.Counter(r.get('tag') for r in rows)
    worlds = sorted({str(r.get('world')) for r in rows}); arms = sorted({str(r.get('arm')) for r in rows})
    seeds = sorted({r.get('seed') for r in rows if isinstance(r.get('seed'), int)})
    marks = collections.Counter(len(r.get('hist', [])) for r in rows)
    devs = collections.Counter(str(r.get('device', r.get('gpu', '?')))[:20] for r in rows)
    prec = collections.Counter(str(r.get('dtype', r.get('prec', r.get('amp', '?')))) for r in rows)
    print(f"{os.path.relpath(f, root)}: n={len(rows)} tags={dict(tags)} worlds={worlds} arms={len(arms)} "
          f"seeds={seeds[0] if seeds else None}-{seeds[-1] if seeds else None}({len(seeds)}) hist_marks={dict(marks)} dev={dict(devs)} prec={dict(prec)}")
keys = collections.Counter()
for f in files:
    for line in open(f, encoding='utf-8'):
        if line.startswith('{'):
            try: keys.update(json.loads(line).keys())
            except Exception: pass
print('KEYS', dict(keys))
