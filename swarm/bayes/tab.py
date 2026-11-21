"""tab.py FILE... -- tabulate exp1 outputs per world: metric, ratio to COVER / TOP / EBDFC (same world, same S)."""
import re, sys, collections
rows = collections.defaultdict(dict)
for f in sys.argv[1:]:
    for l in open(f):
        if '|' not in l: continue
        tag, arm, res = [x.strip() for x in l.split('|')]
        key = re.sub(r' S=\d+', '', tag) + ' S=' + re.search(r'S=(\d+)', tag).group(1)
        rows[key][arm] = (float(res.split()[0]), float(res.split()[2]), res.split('@')[1].strip())
for k in sorted(rows):
    r = rows[k]; print(k)
    ref = {n: r[n][0] for n in ('COVER', 'TOP', 'EBDFC') if n in r}
    for a, (m, se, kk) in sorted(r.items(), key=lambda x: x[1][0]):
        rs = ' '.join(f"{m/v:5.2f}x{n}" for n, v in ref.items())
        print(f"   {a:14s} {m:.5f}±{se:.5f}  {rs}  @{kk}")
