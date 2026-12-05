"""D13: results index built from the repo (no hand edits). One line per result file:
campaign tag, worker node, device/precision INFERRED from the node prefix, preregistration file, analysis file,
commit that first added the file (and date), rows, worlds, arms, seed range, eval marks.
Node-prefix rule (from fedlora.py --node and the launch scripts): k*/s* = Kaggle T4, fp16 (kaggle kernels set FEDLORA_AMP=fp16);
d* = d1 RTX A400, bf16; L* = laptop RTX 4050, bf16; anything else = unknown. Rows themselves carry no device or precision field.
Run: py -3 -I b5_results_index.py <repo root>  -> writes ../results_index.csv and prints a markdown table."""
import json, glob, os, re, subprocess, sys, csv, collections
root = sys.argv[1]
def git(*a):
    return subprocess.run(["git", "-C", root] + list(a), capture_output=True, text=True).stdout.strip()
pre = {os.path.basename(p): os.path.relpath(p, root).replace("\\", "/") for p in glob.glob(os.path.join(root, "code/results/lm/prereg_*.md"))
       + glob.glob(os.path.join(root, "research/**/prereg*.md"), recursive=True)}
ana = {os.path.basename(p): os.path.relpath(p, root).replace("\\", "/") for p in glob.glob(os.path.join(root, "code/results/lm/*analysis*.txt"))
       + glob.glob(os.path.join(root, "research/**/*analysis*.txt"), recursive=True)}
def prereg_for(tag):
    for name, path in pre.items():
        stem = name.removeprefix("prereg_").removesuffix(".md")
        if tag == stem or tag in stem.split("_") or (stem.startswith(tag) and len(tag) >= 3):
            return path
    return ""
def analysis_for(tag):
    for name, path in ana.items():
        if name.startswith(tag + "_") or name.startswith(tag[:3] + "_") and tag[:3] in ("lm3", "lm4", "lm5") and "lm345" in name:
            return path
    return next((p for n, p in ana.items() if n.startswith("lm345") and tag in ("lm3", "lm4", "lm5")), "")
DEV = {"k": ("Kaggle T4", "fp16"), "s": ("Kaggle T4", "fp16"), "d": ("d1 RTX A400", "bf16"), "L": ("laptop RTX 4050", "bf16")}
out = []
for f in sorted(glob.glob(os.path.join(root, "code/results/lm/*.jsonl")) + glob.glob(os.path.join(root, "code/results/lm/*/*.jsonl"))
                + glob.glob(os.path.join(root, "research/d1/lm9_res/*.jsonl"))):
    rel = os.path.relpath(f, root).replace("\\", "/")
    m = re.match(r"(.+?)_w([A-Za-z]?)(\w*)\.jsonl$", os.path.basename(f))
    tag, node = (m.group(1), m.group(2)) if m else (os.path.basename(f)[:-6], "")
    rows = []
    for l in open(f, encoding="utf-8"):
        try: rows.append(json.loads(l))
        except Exception: pass
    rows = [r for r in rows if isinstance(r, dict) and "world" in r and "arm" in r]
    if not rows:
        continue
    seeds = sorted({r["seed"] for r in rows if isinstance(r.get("seed"), int)})
    dev, prec = DEV.get(node, ("unknown", "unknown"))
    if any(r.get("amp") for r in rows):
        prec = {'none': 'fp32'}.get(str(next(r['amp'] for r in rows if r.get('amp'))), str(next(r['amp'] for r in rows if r.get('amp'))))
    add = git("log", "--diff-filter=A", "--format=%h %ad", "--date=short", "--", rel).splitlines()
    out.append(dict(file=rel, tag=tag, node=node or "-", device_inferred=dev, precision_inferred=prec,
                    prereg=prereg_for(tag), analysis=analysis_for(tag), added=add[-1] if add else "untracked",
                    rows=len(rows), worlds=" ".join(sorted({str(r["world"]) for r in rows})),
                    arms=len({r["arm"] for r in rows}), seeds=f"{seeds[0]}-{seeds[-1]} ({len(seeds)})" if seeds else "",
                    marks=" ".join(str(k) for k in sorted({len(r.get('hist', [])) for r in rows}))))
dst = os.path.join(root, "research/2026-12-05_b_workstream/results_index.csv")
with open(dst, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(f"{len(out)} result files indexed -> research/2026-12-05_b_workstream/results_index.csv")
print("| file | tag | device (inferred) | prec | prereg | analysis | added | rows | worlds | seeds |")
print("|---|---|---|---|---|---|---|---|---|---|")
for o in out:
    print(f"| {o['file'].split('/')[-1]} | {o['tag']} | {o['device_inferred']} | {o['precision_inferred']} | {o['prereg'].split('/')[-1] or '-'} | "
          f"{o['analysis'].split('/')[-1] or '-'} | {o['added']} | {o['rows']} | {o['worlds']} | {o['seeds']} |")
c = collections.Counter((o["prereg"] != "", o["device_inferred"] != "unknown") for o in out)
print(f"\nfiles with a prereg: {sum(v for k, v in c.items() if k[0])}/{len(out)}; with a device inferred: {sum(v for k, v in c.items() if k[1])}/{len(out)}")
