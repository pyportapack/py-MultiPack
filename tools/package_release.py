# -*- coding: utf-8 -*-
"""Crea lo zip di release di py-MultiPack.

Uso:  python tools\\package_release.py VERSIONE [EXE] [CARTELLA_OUTPUT]

EXE e' py-MultiPack.exe (predefinito dist\\py-MultiPack.exe).

Contenuto di py-MultiPack_<versione>.zip:

    py-MultiPack.exe        da copiare nella cartella che contiene le
                            sottocartelle di una lettera (es. C:\\X-Software)
    py-MultiPack.ini        INI predefinito (lo stesso che l'exe crea da solo)
    ReadMe\\                 README.md, README.en.md, CHANGELOG.md, LICENSE.txt
    _source\\                sorgenti, BAT di build, test e icone
"""
import os
import subprocess
import sys
import time
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

README_FILES = {  # nome nello zip: file del repository
    'ReadMe/README.md': 'README.md',
    'ReadMe/README.en.md': 'README.en.md',
    'ReadMe/CHANGELOG.md': 'CHANGELOG.md',
    'ReadMe/LICENSE.txt': 'LICENSE',
}

SOURCE_FILES = [
    'pymultipack.py', 'build.bat', 'requirements-build.txt', 'version_info.txt',
    'tests/test_pymultipack.py', 'tests/test_package_release.py', 'tools/package_release.py',
]
SOURCE_DIRS = ['icon', 'alternative-icons']


def tracked_files(folder):
    """File versionati di una cartella del repository (senza sottocartelle).
    Senza git si usano i file .ico e .svg presenti nella cartella."""
    try:
        out = subprocess.run(['git', '-C', REPO, 'ls-files', '--', folder + '/'],
                             capture_output=True, text=True, check=True).stdout
        files = [f.split('/', 1)[1] for f in out.splitlines() if f.count('/') == 1]
        if files:
            return sorted(files)
    except (OSError, subprocess.CalledProcessError):
        pass
    base = os.path.join(REPO, folder)
    return sorted(f for f in os.listdir(base)
                  if f.lower().endswith(('.ico', '.svg')) and os.path.isfile(os.path.join(base, f)))


def dirs_of(path):
    """Tutte le cartelle che contengono path ('a/b/c.txt' -> 'a/', 'a/b/')."""
    parts = path.rstrip('/').split('/')[:-1]
    return ['/'.join(parts[:i + 1]) + '/' for i in range(len(parts))]


def default_ini():
    sys.path.insert(0, REPO)
    import pymultipack
    return pymultipack.DEFAULT_INI.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')


def build(version, exe, outdir):
    entries = [('py-MultiPack.exe', open(exe, 'rb').read()),
               ('py-MultiPack.ini', default_ini())]
    for name, src in README_FILES.items():
        entries.append((name, open(os.path.join(REPO, src), 'rb').read()))
    for src in SOURCE_FILES:
        entries.append(('_source/' + src, open(os.path.join(REPO, src), 'rb').read()))
    for d in SOURCE_DIRS:
        for f in tracked_files(d):
            entries.append(('_source/%s/%s' % (d, f), open(os.path.join(REPO, d, f), 'rb').read()))

    names = {n for n, _ in entries}
    for n, _ in list(entries):
        for d in dirs_of(n):
            if d not in names:
                names.add(d)
                entries.append((d, None))
    entries.sort(key=lambda e: e[0].lower())

    os.makedirs(outdir, exist_ok=True)
    zpath = os.path.join(outdir, 'py-MultiPack_%s.zip' % version)
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in entries:
            if data is None:  # cartella
                zi = zipfile.ZipInfo(name, time.localtime()[:6])
                zi.external_attr = 0x10  # attributo MS-DOS "directory"
                z.writestr(zi, b'')
            else:
                z.writestr(name, data)
    return zpath


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    version = sys.argv[1]
    exe = sys.argv[2] if len(sys.argv) > 2 else os.path.join(REPO, 'dist', 'py-MultiPack.exe')
    outdir = sys.argv[3] if len(sys.argv) > 3 else os.path.join(REPO, 'dist')
    print(build(version, exe, outdir))
    return 0


if __name__ == '__main__':
    sys.exit(main())
