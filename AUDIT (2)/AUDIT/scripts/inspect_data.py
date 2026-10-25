"""Read-only source snapshot and raw-result schema inventory."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "AUDIT"

def shape(x, depth=0):
    if depth >= 3:
        return type(x).__name__ + (f"[{len(x)}]" if isinstance(x, (dict, list)) else "")
    if isinstance(x, dict):
        keys = list(x)
        return {"count": len(x), "keys": keys[:15], "sample": {k: shape(x[k], depth+1) for k in keys[:2]}}
    if isinstance(x, list):
        return {"len": len(x), "first": shape(x[0], depth+1) if x else None}
    return x

def main():
    manifest = {}
    for path in sorted(ROOT.rglob("*")):
        if path.is_file() and "AUDIT" not in path.relative_to(ROOT).parts and ".git" not in path.parts:
            manifest[str(path.relative_to(ROOT)).replace("\\", "/")] = hashlib.sha256(path.read_bytes()).hexdigest()
    dest = AUDIT / "source_manifest.json"
    if dest.exists():
        original = json.loads(dest.read_text())
        changes = [k for k in original if original[k] != manifest.get(k)]
        additions = sorted(set(manifest) - set(original))
        print(json.dumps({"original_file_count":len(original),"changed_or_missing":changes,"added_outside_AUDIT":additions}))
        if changes or additions:
            sys.exit(1)
    else:
        dest.write_text(json.dumps(manifest,indent=2), encoding="utf-8")
        print(f"Recorded SHA256 for {len(manifest)} existing files")
    schemas = {}
    for path in sorted((ROOT / "code/results").rglob("*")):
        if path.suffix == ".json":
            obj=json.loads(path.read_text(encoding="utf-8"))
        elif path.suffix == ".jsonl":
            lines=path.read_text(encoding="utf-8").splitlines()
            obj=[json.loads(line) for line in lines if line.strip()]
        else:
            continue
        schemas[str(path.relative_to(ROOT)).replace("\\","/")] = shape(obj)
    (AUDIT / "data_schemas.json").write_text(json.dumps(schemas,indent=2),encoding="utf-8")
    for name, schema in schemas.items():
        print(name, json.dumps(schema))

if __name__ == "__main__":
    main()
