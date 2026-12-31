"""Which of our files are in a repository, byte for byte? Compares git blob ids. usage: inrepo.py FOLDER repo=gitdir ..."""
import hashlib, os, subprocess, sys, zipfile, collections
root = sys.argv[1]; where = {}
for a in sys.argv[2:]:
    name, d = a.split("=")
    refs = [l.split()[1] for l in subprocess.run(["git","-C",d,"for-each-ref","--format=%(objectname) %(refname)"],capture_output=True,text=True).stdout.splitlines()]
    main = "refs/remotes/origin/main" if "refs/remotes/origin/main" in refs else "refs/heads/main"
    for ref in [main] + [r for r in refs if r != main]:
        for l in subprocess.run(["git","-C",d,"ls-tree","-r",ref],capture_output=True,text=True).stdout.splitlines():
            meta, path = l.split("\t",1); where.setdefault(meta.split()[2], (name, "main" if ref == main else ref.replace("refs/","").replace("remotes/origin/",""), path))
blob = lambda b: hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
out = collections.defaultdict(list)
for dp, dn, fn in os.walk(root):
    dn[:] = [d for d in dn if d not in ("__pycache__", ".task-notes", "uploads", "screenshots")]
    for f in fn:
        p = os.path.join(dp, f); b = open(p,"rb").read(); w = where.get(blob(b))
        if w is None and f.endswith(".zip"):
            z = zipfile.ZipFile(p); names = [n for n in z.namelist() if not n.endswith("/")]
            miss = [n for n in names if blob(z.read(n)) not in where]
            w = ("zip", f"{len(names)-len(miss)} of {len(names)} files inside are in a repo", "missing: " + ", ".join(miss[:12]) + (" …" if len(miss) > 12 else ""))
        out[os.path.relpath(p, root)] = (len(b), w)
for p in sorted(out):
    n, w = out[p]; print(("NO  " if w is None else "ZIP " if w[0] == "zip" else "yes "), n, p, "" if w is None else "| " + " ".join(w))
