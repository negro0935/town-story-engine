"""Preflight: python blocky.py doctor [--install]

Checks that the required packages import (skia-python, numpy, imageio-ffmpeg + its ffmpeg binary) and reports the
optional one (faster-whisper for word timings from a voice). If something is missing it checks whether pip can reach
the package index and says in plain words what to do. --install runs pip (wheels preferred; on a system-managed
Python it installs for this user only). Never prints environment variables or secrets.
"""
import importlib
import os
import subprocess
import sys

from . import usable_cpus

REQUIRED = [('skia', 'skia-python'), ('numpy', 'numpy'), ('imageio_ffmpeg', 'imageio-ffmpeg')]
OPTIONAL = [('faster_whisper', 'faster-whisper', 'word timings from a voice (not needed for `silent` or --from)')]

NO_NET = ('pip cannot reach the package index, so the packages cannot be installed here.\n'
          'Turn on Code execution and file creation and Use internet while making files in Settings > Capabilities '
          'on claude.ai in your browser (not in the app), then start a NEW chat.')


def _try(mod):
    try:
        importlib.import_module(mod)
        return True, ''
    except Exception as e:
        return False, '%s: %s' % (type(e).__name__, str(e).split('\n')[0][:120])


def index_reachable(timeout=8.0):
    import urllib.request
    url = os.environ.get('PIP_INDEX_URL', 'https://pypi.org/simple/').rstrip('/') + '/pip/'
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return 200 <= r.status < 400
    except Exception:
        return False


def _pip(args):
    cmd = [sys.executable, '-m', 'pip', 'install', '--disable-pip-version-check', '--no-input',
           '--prefer-binary', '--retries', '1', '--timeout', '20'] + args
    print('running: pip install %s requirements.txt' % ' '.join(cmd[5:-1]), flush=True)
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        return 1, 'pip timed out after 15 minutes'
    return r.returncode, (r.stdout or '') + (r.stderr or '')


def install(req):
    base = ['-r', req]
    rc, out = _pip(base)
    if rc and 'externally-managed' in out:
        # a system-managed Python (phone sandbox, Debian/Ubuntu, Homebrew): this user's packages only, never the OS's
        rc, out = _pip(['--user', '--break-system-packages'] + base)
        if rc and 'not visible' in out:          # no per-user package folder here (some sandboxes): last resort
            rc, out = _pip(['--break-system-packages'] + base)
    elif rc and 'ermission' in out:
        rc, out = _pip(['--user'] + base)
    return rc, out[-600:]


def main(argv):
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    n, total = usable_cpus(), os.cpu_count()
    print('python %s on %s, %s CPU(s)%s' % (sys.version.split()[0], sys.platform, n,
                                          '' if n == total else ' usable (of %s)' % total))
    if sys.version_info < (3, 12):
        print('DOCTOR FAILED: Python 3.12 or newer is needed (this is %s).' % sys.version.split()[0])
        return 3
    missing = []
    for mod, pkg in REQUIRED:
        ok, err = _try(mod)
        print('  %-16s %s' % (pkg, 'OK' if ok else 'MISSING (%s)' % err))
        if not ok:
            missing.append(pkg)
    if 'imageio-ffmpeg' not in missing:
        try:
            import imageio_ffmpeg
            exe = os.environ.get('BLOCKY_FFMPEG') or imageio_ffmpeg.get_ffmpeg_exe()
            r = subprocess.run([exe, '-version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
            print('  %-16s %s' % ('ffmpeg', 'OK' if r.returncode == 0 else 'FAILED to run'))
            if r.returncode != 0:
                missing.append('imageio-ffmpeg')
        except Exception as e:
            print('  %-16s FAILED (%s)' % ('ffmpeg', type(e).__name__))
            missing.append('imageio-ffmpeg')
    for mod, pkg, why in OPTIONAL:
        ok, _ = _try(mod)
        print('  %-16s %s' % (pkg, 'OK' if ok else 'not installed (optional: %s)' % why))
    if not missing:
        print('DOCTOR OK: ready to make Shorts.')
        return 0
    print('\nMissing: %s' % ', '.join(missing))
    req = os.path.join(here, 'requirements.txt')
    if '--install' not in argv and not index_reachable():
        print('\n' + NO_NET)
        print('\nDOCTOR FAILED: no network for pip.')
        return 3
    if '--install' in argv:
        print('\nInstalling from requirements.txt ...', flush=True)
        rc, tail = install(req)
        if rc:
            print(tail)
            print('\npip failed. If it could not download anything:\n' + NO_NET)
            print('\nDOCTOR FAILED: pip could not install the packages.')
            return 3
        print('\nInstalled. Run `python blocky.py doctor` again to confirm.')
        return 0
    print('\nThe package index is reachable. Run `python blocky.py doctor --install`, then doctor again.')
    print('\nDOCTOR FAILED: packages missing.')
    return 3
