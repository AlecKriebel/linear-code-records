#!/usr/bin/env python3
"""Build the source-and-verification archive of a release.

The archive holds the tracked files of one commit, exactly as `git archive` gives them, under a top folder
linear-code-records-<version>/, plus MANIFEST.json with the size and SHA-256 of every other file and the commit
they come from.  The zip is deterministic: the same commit gives the same bytes.

usage: package.py [commit] [outfile]        defaults: HEAD, ./linear-code-records-<version>.zip
"""
import hashlib, io, json, os, re, subprocess, sys, tarfile, zipfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
git = lambda *a: subprocess.run(['git', '-C', ROOT, *a], capture_output=True, check=True).stdout
commit = git('rev-parse', (sys.argv[1] if len(sys.argv) > 1 else 'HEAD') + '^{commit}').decode().strip()
when = git('show', '-s', '--format=%cd', '--date=format-local:%Y %m %d %H %M %S', commit).decode().split()
files = {}
with tarfile.open(fileobj=io.BytesIO(git('archive', '--format=tar', commit))) as tar:
    for m in tar.getmembers():
        if m.isfile(): files[m.name] = (tar.extractfile(m).read(), m.mode)
version = re.search(r'^version:\s*(\S+)', files['CITATION.cff'][0].decode(), re.M).group(1)
top = f'linear-code-records-{version}/'
manifest = {'version': version, 'repository': 'https://github.com/AlecKriebel/linear-code-records', 'git_commit': commit,
            'files': [{'path': p, 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()} for p, (b, _) in sorted(files.items())]}
files['MANIFEST.json'] = ((json.dumps(manifest, indent=2) + '\n').encode(), 0o644)
out = sys.argv[2] if len(sys.argv) > 2 else f'linear-code-records-{version}.zip'
stamp = tuple(max(int(x), lo) for x, lo in zip(when, (1980, 1, 1, 0, 0, 0)))
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p, (b, mode) in sorted(files.items()):
        zi = zipfile.ZipInfo(top + p, date_time=stamp); zi.compress_type = zipfile.ZIP_DEFLATED
        zi.external_attr = ((0o100755 if mode & 0o100 else 0o100644) << 16)
        z.writestr(zi, b)
print(f'{out}: {len(files)} files from commit {commit}, {os.path.getsize(out)} bytes, sha256 {hashlib.sha256(open(out, "rb").read()).hexdigest()}')
