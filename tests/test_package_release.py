# -*- coding: utf-8 -*-
"""Test dello zip di release e della coerenza delle versioni."""
import os
import re
import shutil
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, ROOT)

import package_release  # noqa: E402
import pymultipack  # noqa: E402


class TestPackage(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_zip(self):
        exe = os.path.join(self.d, 'py-MultiPack.exe')
        with open(exe, 'wb') as f:
            f.write(b'MZ')
        z = zipfile.ZipFile(package_release.build('9.9', exe, self.d))
        names = z.namelist()
        self.assertEqual(os.path.basename(z.filename), 'py-MultiPack_9.9.zip')
        for n in ('py-MultiPack.exe', 'py-MultiPack.ini', 'ReadMe/README.md', 'ReadMe/LICENSE.txt',
                  '_source/pymultipack.py', '_source/icon/default.ico', '_source/alternative-icons/blu_S.ico'):
            self.assertIn(n, names)
        ini = z.read('py-MultiPack.ini')
        self.assertIn(b'\r\n', ini)
        self.assertNotIn(b'\r\r', ini)


class TestVersions(unittest.TestCase):
    def test_same_version_everywhere(self):
        v = pymultipack.PY_MULTIPACK_VERSION
        info = open(os.path.join(ROOT, 'version_info.txt'), encoding='utf-8').read()
        self.assertIn("StringStruct('ProductVersion', '%s')" % v, info)
        changelog = open(os.path.join(ROOT, 'CHANGELOG.md'), encoding='utf-8').read()
        self.assertRegex(changelog, r'(?m)^## %s( |$)' % re.escape(v))
        readme = open(os.path.join(ROOT, 'README.md'), encoding='utf-8').readline()
        self.assertEqual(readme.strip(), '# py-MultiPack %s' % v)


if __name__ == '__main__':
    unittest.main()
