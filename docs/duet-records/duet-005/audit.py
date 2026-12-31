"""Which integer map seeds do the published files of both repositories name? Reads files only, runs nothing."""
import re, subprocess, sys, csv, io, gzip, collections
out = collections.defaultdict(set)
def git(repo, *a, raw=False):
    r = subprocess.run(['git', '-C', repo, *a], capture_output=True); return r.stdout if raw else r.stdout.decode('utf8', 'replace')
for repo, only in ((sys.argv[1], r'.'), (sys.argv[2], r'(?i)swarm|skn|search|walker|share')):
    refs = git(repo, 'for-each-ref', '--format=%(refname)', 'refs/remotes').split(); seen = {}
    for ref in refs:
        for line in git(repo, 'ls-tree', '-r', ref).splitlines():
            meta, path = line.split('\t', 1); seen.setdefault(meta.split()[2], path)
    for blob, path in seen.items():
        if not re.search(only, path) or not re.search(r'\.(py|md|txt|csv|csv\.gz|json|hpp|cpp|sh|log)$', path): continue
        raw = git(repo, 'cat-file', 'blob', blob, raw=True)
        if path.endswith('.gz'): raw = gzip.decompress(raw)
        text = raw.decode('utf8', 'replace'); tag = repo.split('/')[-1] + ':' + path
        if '.csv' in path:
            rows = list(csv.reader(io.StringIO(text)))
            if rows and 'seed' in rows[0]:
                i = rows[0].index('seed'); v = {int(r[i]) for r in rows[1:] if len(r) > i and r[i].isdigit()}
                if v: out[tag].add((min(v), max(v), len(v), 'csv column'))
            continue
        for m in re.finditer(r'(?i)seeds?\D{0,40}?(\d{1,9})\s*(?:-|–|\.\.\.?|to|through)\s*(\d{1,9})', text):
            a, b = int(m[1]), int(m[2]); 
            if a < b: out[tag].add((a, b, b - a + 1, 'text'))
        for m in re.finditer(r'range\((\d{2,9}),\s*(\d{2,9})\)', text): out[tag].add((int(m[1]), int(m[2]) - 1, int(m[2]) - int(m[1]), 'code'))
        for m in re.finditer(r'(?i)seed\w*\s*(?:=|:)?\s*(\d{3,9})\b', text): out[tag].add((int(m[1]), int(m[1]), 1, 'single'))
by = collections.defaultdict(set)
for t, v in out.items():
    for x in v:
        if x[0] < 70000 or x[2] > 1: by[x[:3]].add(t)
for k in sorted(by): print(k, len(by[k]), sorted(by[k])[0][:80])
