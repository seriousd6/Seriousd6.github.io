"""Make one commit on top of origin/master from chosen files, without touching the working tree or the shared index.

usage: python scripts/step8/publish.py REPO MESSAGE_FILE --from-commit REF PATH... --from-tree PATH...
  --from-commit REF PATH...  take these paths as they are in commit REF
  --from-tree PATH...        take these paths from the working tree (git hash-object applies the repo's eol rules)
The offline manifest is rebuilt from the resulting tree's file list, with the rules in scripts/build-offline-manifest.py.
Prints the new commit id; pushing is left to the caller.
"""
import importlib.util, json, os, subprocess, sys, tempfile

repo, msgfile, *rest = sys.argv[1:]
os.chdir(repo)


def git(*a, env=None, inp=None):
    r = subprocess.run(['git', *a], capture_output=True, env=env, input=inp)
    if r.returncode:
        sys.exit(f'git {a[0]} failed: {r.stderr.decode(errors="replace")}')
    return r.stdout.decode('utf-8', errors='replace').strip()


commit_paths, tree_paths, mode, ref = [], [], None, None
i = 0
while i < len(rest):
    a = rest[i]
    if a == '--from-commit':
        mode, ref = 'c', rest[i + 1]; i += 2; continue
    if a == '--from-tree':
        mode = 't'; i += 1; continue
    (commit_paths if mode == 'c' else tree_paths).append(a); i += 1

idx = tempfile.NamedTemporaryFile(delete=False).name
os.unlink(idx)
env = dict(os.environ, GIT_INDEX_FILE=idx)
base = git('rev-parse', 'origin/master')
git('read-tree', base, env=env)
for p in commit_paths:
    line = git('ls-tree', ref, '--', p)
    if not line:
        sys.exit(f'{p} not in {ref}')
    m, _, sha = line.split('\t')[0].split()
    git('update-index', '--add', '--cacheinfo', f'{m},{sha},{p}', env=env)
for p in tree_paths:
    sha = git('hash-object', '-w', '--path', p, p)
    git('update-index', '--add', '--cacheinfo', f'100644,{sha},{p}', env=env)
tree = git('write-tree', env=env)

# the manifest, from the tree's file list
# load the manifest rules as they are on origin/master, not from a possibly stale working tree
_src = git('show', f'{base}:scripts/build-offline-manifest.py')
_tmp = tempfile.NamedTemporaryFile('w', suffix='.py', prefix='_bom_origin_', dir='scripts', delete=False, encoding='utf-8')
_tmp.write(_src); _tmp.close()
spec = importlib.util.spec_from_file_location('bom', _tmp.name)
bom = importlib.util.module_from_spec(spec); spec.loader.exec_module(bom)
os.unlink(_tmp.name)
rows = git('ls-tree', '-r', '-l', tree, 'data/').splitlines()
sizes = {}
for r in rows:
    meta, path = r.split('\t', 1)
    sizes[path] = int(meta.split()[3])
files = sorted(f for f in sizes if not f.endswith('.md') and not f.startswith(bom.EXCLUDE))
by = {g[0]: [] for g in bom.GROUPS}
rules = sorted(((p, gid) for gid, _, _, pre, _ in bom.GROUPS for p in pre), key=lambda r: -len(r[0]))
loose = []
for f in files:
    gid = next((g for p, g in rules if f.startswith(p)), None)
    (by[gid] if gid else loose).append(f)
if loose:
    sys.exit(f'files in no category: {loose[:5]}')
groups = [{'id': gid, 'label': label, 'desc': desc, 'count': len(by[gid]), 'bytes': sum(sizes[f] for f in by[gid]),
           'pages': pages, 'files': by[gid]} for gid, label, desc, _, pages in bom.GROUPS]
man = json.dumps({'groups': groups}, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
sha = git('hash-object', '-w', '--stdin', inp=man)
git('update-index', '--add', '--cacheinfo', f'100644,{sha},data/offline-manifest.json', env=env)
tree = git('write-tree', env=env)
new = git('commit-tree', tree, '-p', base, '-F', msgfile)
os.unlink(idx)
print(new)
print(git('diff', '--stat', base, new).splitlines()[-1], file=sys.stderr)
