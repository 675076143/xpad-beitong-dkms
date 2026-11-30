#!/usr/bin/env python3
"""Build local source package and actual driver with DKMS in NEW isolated trees.

Never installs the package/module, runs depmod, or loads/unloads a module.
Usage: python tests/validate_local.py /absolute/new/evidence-directory
Requires installed makepkg, fakeroot, DKMS and every requested target header.
Optional target arguments follow the evidence directory; default is all mapped releases.
"""
from pathlib import Path
import hashlib
import os
import re
import shutil
import subprocess
import sys

repo = Path(__file__).resolve().parents[1]
target_sources = dict(re.findall(r'^XPAD_SOURCE_(\S+) := (sources/\S+)$',
                                (repo / 'Makefile').read_text(), re.MULTILINE))
if not target_sources:
    raise SystemExit('No exact kernel targets found in Makefile')
if len(sys.argv) < 2:
    raise SystemExit('Usage: validate_local.py NEW_EVIDENCE_DIRECTORY [KERNEL ...]')
targets = list(dict.fromkeys(sys.argv[2:] or target_sources))
unknown = set(targets) - target_sources.keys()
if unknown:
    raise SystemExit('Unsupported target: ' + ', '.join(sorted(unknown)))
out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=False)
env = os.environ.copy()
for key in ('LLVM', 'XPAD_LLVM', 'CC', 'LD', 'MAKEFLAGS', 'MFLAGS', 'KBUILD_OUTPUT', 'KBUILD_EXTMOD'):
    env.pop(key, None)
# Only the isolated, never-installed test outputs are unsigned. No config edited.
env['try_sign_modules'] = 'false'
(out / 'tmp').mkdir()
env['TMPDIR'] = str(out / 'tmp')


def run(name, args, cwd=repo, expected=0):
    p = subprocess.run(args, cwd=cwd, env=env, text=True,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (out / (name + '.log')).write_text('$ ' + ' '.join(args) + '\n' + p.stdout + f'\nexit={p.returncode}\n')
    if p.returncode != expected:
        raise RuntimeError(f'{name} exit={p.returncode}; see {out}')
    print(f'{name}: exit={p.returncode} (expected {expected})', flush=True)
    return p.stdout


run('unit', [sys.executable, 'tests/test_package.py'])
srcinfo = (repo / '.SRCINFO').read_text()
version = re.search(r'^\s*pkgver = (\S+)$', srcinfo, re.MULTILINE).group(1)
build = out / 'package'
build.mkdir()
for name in ['PKGBUILD', *re.findall(r'^\s*source = (\S+)$', srcinfo, re.MULTILINE)]:
    shutil.copy2(repo / name, build / name)
env.update(PKGDEST=str(build), BUILDDIR=str(build), SRCDEST=str(build))
package_paths = run('package-path', ['makepkg', '--packagelist'], cwd=build).splitlines()
archive, = (Path(path) for path in package_paths)
if archive.parent != build:
    raise RuntimeError(f'Unexpected package destination: {archive}')
run('package', ['makepkg'], cwd=build)
listing = run('archive-list', ['bsdtar', '-tf', str(archive)])
module_dir = f'usr/src/xpad-beitong-{version}/'
allowed = {'.BUILDINFO', '.MTREE', '.PKGINFO', 'usr/', 'usr/src/',
           module_dir, module_dir + 'sources/'} | {
               module_dir + name for name in (*target_sources.values(), 'Makefile', 'Kbuild', 'dkms.conf', 'SOURCES.md')}
assert set(listing.splitlines()) == allowed, listing
stage = out / 'stage'
stage.mkdir()
run('archive-extract', ['bsdtar', '-xf', str(archive), '-C', str(stage)])
source = stage / 'usr/src'
state = out / 'state'
install = out / 'install'
state.mkdir()
install.mkdir()
common = ['-m', 'xpad-beitong', '-v', version, '--dkmstree', str(state),
          '--sourcetree', str(source), '--installtree', str(install)]
run('dkms-add', ['dkms', 'add', *common])
rows = []
for kernel in targets:
    run('dkms-' + kernel, ['dkms', 'build', *common, '-k', kernel,
                          '--kernelsourcedir', f'/usr/lib/modules/{kernel}/build', '-j', '2'])
    module = state / 'xpad-beitong' / version / kernel / os.uname().machine / 'module/xpad.ko'
    assert module.is_file()
    vermagic = run('vermagic-' + kernel, ['modinfo', '-F', 'vermagic', str(module)]).strip()
    assert vermagic.split()[0] == kernel, vermagic
    rows.append(f'{kernel}: built, vermagic={vermagic}, sha256={hashlib.sha256(module.read_bytes()).hexdigest()}')
run('dkms-status', ['dkms', 'status', *common])
run('unsupported', ['dkms', 'build', *common, '-k', 'unsupported-test-kernel',
                    '--kernelsourcedir', f'/usr/lib/modules/{targets[0]}/build'], expected=77)
assert not list(install.iterdir()), 'isolation install tree must stay empty'
(out / 'summary.txt').write_text('\n'.join(rows) + '\nNo package/module installation or live-driver changes.\n')
print('\n'.join(rows))
