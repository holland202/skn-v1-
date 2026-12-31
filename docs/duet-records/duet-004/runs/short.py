# Run in examples/diversity-006 at b8175bd. Seeds 72600000 to 72600255, already used by the study. Adds arm P: own fading memory only.
import subprocess, sys, tempfile
from pathlib import Path
from statistics import mean, stdev
core = subprocess.check_output([sys.executable, '-c', Path('run.py').read_text().split('driver =')[0] + '\nprint(core)'], text=True)
for old, new in (('struct Agent {', 'struct Agent { Counts mine;'), ('b.fast.age();', 'b.fast.age(); b.mine.age();'),
    ('double score=memory6.score(z,k);', 'double score=policy==5?mine.estimate(k):memory6.score(z,k);'),
    ('r.log(z,hit);', 'if(!b.own[z]&&!b.known[z])b.mine.add(k,hit); r.log(z,hit);'),  # a cell a teammate emptied unheard counts as a failure
    ('return policy>=3?9:1;', 'return policy>=3&&policy<5?9:1;')):
    assert core.count(old) == 1; core = core.replace(old, new)
main = r'''int main(){ init(); for(int s=72600000;s<72600256;s++){ World w(s);env5.build(w); Rng r{mt19937_64(s+4000000000ULL)}; X=22+r.pick(21);Y=22+r.pick(21);
 for(shape=0;shape<2;shape++)for(int loss:{0,30,60,90})for(policy=0;policy<6;policy++)cout<<shape<<' '<<loss<<' '<<policy<<' '<<play(w,0,loss,0,Hub,0,Mapper).finds<<'\n'; } }'''
with tempfile.TemporaryDirectory() as d:
    Path(d, 't.cpp').write_text(core + main); Path(d, 'table.txt').write_bytes(Path('../diversity-001/table.txt').read_bytes())
    subprocess.run(['g++', '-O2', '-std=c++17', 't.cpp'], cwd=d, check=True)
    out = subprocess.run(['./a.out'], cwd=d, check=True, capture_output=True, text=True).stdout
F = {}
for line in out.splitlines(): h, l, p, f = map(int, line.split()); F.setdefault((h, l, p), []).append(f)
for h in (0, 1):
    for l in (0, 30, 60, 90):
        t = f'{["straight", "wavy"][h]:8s} {l:2d}%  ' + ' '.join(f'{"GFOLMP"[p]} {mean(F[h, l, p]):.2f}' for p in range(6))
        for p in (0, 1, 2):
            v = [a - b for a, b in zip(F[h, l, 5], F[h, l, p])]; q = 2.9 * stdev(v) / 16; t += f' | P-{"GFO"[p]} {mean(v):+.2f} [{mean(v)-q:+.2f}, {mean(v)+q:+.2f}]'
        print(t)
