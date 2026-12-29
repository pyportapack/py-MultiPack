# -*- coding: utf-8 -*-
"""Test di py-MultiPack (solo libreria standard: python -m unittest)."""
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pymultipack as mp  # noqa: E402


def touch(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').close()


class FakeDevices:
    """Unita' simulate: lettera -> destinazione come la restituisce QueryDosDevice."""

    def __init__(self, devices=None, remembered=()):
        self.network = set(remembered)
        self.devices = {k: list(v) for k, v in (devices or {}).items()}

    def query(self, letter):
        stack = self.devices.get(letter)
        return stack[-1] if stack else None

    def define(self, letter, target):
        self.devices.setdefault(letter, []).append('\\??\\' + target)
        return True

    def remove(self, letter):
        stack = self.devices.get(letter)
        if not stack:
            return False
        stack.pop()
        return True

    def remembered(self):
        return self.network


class Base(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.started = []

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def cfg(self, **kw):
        c = mp.Config(base_folder=self.d, exes={'py-PortaPack': ['py-PortaPack.exe'],
                                                'winPenPack': ['winPenPackNet.exe']})
        for k, v in kw.items():
            setattr(c, k, v)
        return c

    def start(self, path, cwd):
        self.started.append((path, cwd))

    def wpp(self, letter):
        os.makedirs(os.path.join(self.d, letter, 'winPenPack'))
        touch(os.path.join(self.d, letter, 'winPenPackNet.exe'))

    def ppp(self, letter):
        os.makedirs(os.path.join(self.d, letter, 'py-PortaPack'))
        touch(os.path.join(self.d, letter, 'py-PortaPack.exe'))


class TestConfig(Base):
    def test_letters(self):
        self.assertEqual(mp.letters('a B,d;O  b A:'), ['A', 'B', 'D', 'O'])
        self.assertEqual(mp.letters(''), [])

    def test_no_ini(self):
        ini = os.path.join(self.d, 'py-MultiPack.ini')
        c = mp.load_config(ini, self.d)
        self.assertFalse(os.path.exists(ini))               # non viene creato
        self.assertEqual(c.priority, 'py-PortaPack')
        self.assertEqual(c.base_folder, self.d)
        self.assertEqual(c.instances, [])
        self.assertFalse(c.use_subst)
        self.assertEqual(c.exes['winPenPack'], ['winPenPackNet.exe'])

    def test_values(self):
        ini = os.path.join(self.d, 'py-MultiPack.ini')
        with open(ini, 'w', encoding='utf-8') as f:
            f.write('[MultiPack]\nBaseFolder=..\\X\nInstances=A B D O\nExclude=t\nUseSubst=True\n'
                    'PyPortaPackExe=uno.exe; due.exe\n')
        c = mp.load_config(ini, os.path.join(self.d, 'sub'))
        self.assertEqual(c.base_folder, os.path.join(self.d, 'X'))
        self.assertEqual(c.instances, ['A', 'B', 'D', 'O'])
        self.assertEqual(c.exclude, ['T'])
        self.assertTrue(c.use_subst)
        self.assertEqual(c.exes['py-PortaPack'], ['uno.exe', 'due.exe'])
        self.assertEqual(c.exes['winPenPack'], ['winPenPackNet.exe'])  # predefinito
        self.assertEqual(c.priority, 'py-PortaPack')  # predefinito

    def test_create_ini(self):
        ini = os.path.join(self.d, 'py-MultiPack.ini')
        ok, _ = mp.create_ini(ini)
        self.assertTrue(ok)
        with open(ini, encoding='utf-8') as f:
            text = f.read()
        self.assertIn(';MenuPriority=winPenPack', text)
        self.assertEqual(mp.load_config(ini, self.d).priority, 'py-PortaPack')
        with open(ini, 'w', encoding='utf-8') as f:
            f.write('[MultiPack]\nUseSubst=true\n')
        ok, _ = mp.create_ini(ini)                          # gia' presente: non si tocca
        self.assertFalse(ok)
        self.assertTrue(mp.load_config(ini, self.d).use_subst)

    def test_menu_priority_ini(self):
        ini = os.path.join(self.d, 'py-MultiPack.ini')
        with open(ini, 'w', encoding='utf-8') as f:
            f.write('[MultiPack]\nMenuPriority=winPenPack\n')
        self.assertEqual(mp.load_config(ini, self.d).priority, 'winPenPack')


class TestDetect(Base):
    def test_structures(self):
        self.wpp('A')
        self.ppp('B')
        self.wpp('C')
        self.ppp('C')                                     # entrambe: vince py-PortaPack
        os.makedirs(os.path.join(self.d, 'D', 'winPenPack'))  # struttura senza menu
        os.makedirs(os.path.join(self.d, 'E'))            # niente struttura
        touch(os.path.join(self.d, 'F', 'winPenPackNet.exe'))  # exe senza struttura
        os.makedirs(os.path.join(self.d, 'XY', 'winPenPack'))  # nome di due lettere: ignorata
        found = {s.letter: s for s in mp.find_suites(self.cfg())}
        self.assertEqual(sorted(found), ['A', 'B', 'C', 'D', 'E', 'F'])
        self.assertEqual((found['A'].kind, found['A'].exe), ('winPenPack', 'winPenPackNet.exe'))
        self.assertEqual((found['B'].kind, found['B'].exe), ('py-PortaPack', 'py-PortaPack.exe'))
        self.assertEqual(found['C'].kind, 'py-PortaPack')
        for k in 'DEF':
            self.assertIsNone(found[k].exe)
        self.assertIn('senza il suo menu', found['D'].note)

    def test_py_structure_without_menu_falls_back(self):
        self.wpp('A')
        os.makedirs(os.path.join(self.d, 'A', 'py-PortaPack'))
        (s,) = mp.find_suites(self.cfg())
        self.assertEqual(s.kind, 'winPenPack')

    def test_both_menus_in_winpenpack_structure(self):
        self.wpp('A')
        touch(os.path.join(self.d, 'A', 'py-PortaPack.exe'))
        (s,) = mp.find_suites(self.cfg())
        self.assertEqual((s.kind, s.exe), ('winPenPack', 'py-PortaPack.exe'))

    def test_menu_priority_winpenpack(self):
        self.wpp('A')
        touch(os.path.join(self.d, 'A', 'py-PortaPack.exe'))
        self.ppp('B')
        (a, b) = mp.find_suites(self.cfg(priority='winPenPack'))
        self.assertEqual((a.kind, a.exe), ('winPenPack', 'winPenPackNet.exe'))
        self.assertEqual((b.kind, b.exe), ('py-PortaPack', 'py-PortaPack.exe'))

    def test_menu_priority_values(self):
        for v in ('winPenPack', 'WINPENPACK', ' wpp ', 'winPenPackNet.exe'):
            self.assertEqual(mp.menu_priority(v), 'winPenPack')
        for v in ('', 'py-PortaPack', 'altro'):
            self.assertEqual(mp.menu_priority(v), 'py-PortaPack')

    def test_instances_and_exclude(self):
        for l in 'ABDOT':
            self.wpp(l)
        self.assertEqual([s.letter for s in mp.find_suites(self.cfg(exclude=['T']))], list('ABDO'))
        got = mp.find_suites(self.cfg(instances=['O', 'A', 'Z']))
        self.assertEqual([s.letter for s in got], ['O', 'A', 'Z'])
        self.assertEqual(got[2].note, 'cartella non trovata')

    def test_lowercase_folder(self):
        self.wpp('b')
        (s,) = mp.find_suites(self.cfg())
        self.assertEqual(s.letter, 'B')
        self.assertTrue(s.folder.endswith(os.sep + 'b'))


class TestRun(Base):
    def test_direct(self):
        self.wpp('A')
        self.ppp('B')
        os.makedirs(os.path.join(self.d, 'R'))
        n, lines, err = mp.run(self.cfg(), None, self.start)
        self.assertEqual((n, err), (2, False))
        self.assertEqual(self.started, [
            (os.path.join(self.d, 'A', 'winPenPackNet.exe'), os.path.join(self.d, 'A')),
            (os.path.join(self.d, 'B', 'py-PortaPack.exe'), os.path.join(self.d, 'B'))])
        self.assertTrue(any(l.startswith('[SALTATA] R') for l in lines))

    def test_subst(self):
        self.wpp('A')
        self.wpp('B')
        dev = FakeDevices({'B': ['\\??\\C:\\altrove\\B', '\\??\\C:\\ancora\\B']})  # subst vecchi
        n, lines, err = mp.run(self.cfg(use_subst=True), dev, self.start)
        self.assertEqual((n, err), (2, False))
        self.assertEqual(dev.devices['A'], ['\\??\\' + os.path.join(self.d, 'A')])
        self.assertEqual(dev.devices['B'], ['\\??\\' + os.path.join(self.d, 'B')])
        self.assertEqual(self.started, [('A:\\winPenPackNet.exe', 'A:\\'), ('B:\\winPenPackNet.exe', 'B:\\')])

    def test_subst_already_mapped(self):
        self.wpp('A')
        dev = FakeDevices({'A': ['\\??\\' + os.path.join(self.d, 'A')]})
        n, lines, err = mp.run(self.cfg(use_subst=True), dev, self.start)
        self.assertEqual(len(dev.devices['A']), 1)
        self.assertIn('gia\' collegata', lines[-2])

    def test_subst_real_drive(self):
        self.wpp('C')
        dev = FakeDevices({'C': ['\\Device\\HarddiskVolume3']})
        n, lines, err = mp.run(self.cfg(use_subst=True), dev, self.start)
        self.assertEqual((n, err), (1, True))          # parte comunque, dalla cartella
        self.assertEqual(dev.devices['C'], ['\\Device\\HarddiskVolume3'])
        self.assertEqual(self.started, [(os.path.join(self.d, 'C', 'winPenPackNet.exe'), os.path.join(self.d, 'C'))])

    def test_start_error(self):
        self.wpp('A')

        def fail(path, cwd):
            raise OSError(2, 'non trovato')
        n, lines, err = mp.run(self.cfg(), None, fail)
        self.assertEqual((n, err), (0, True))

    def test_missing_base(self):
        n, lines, err = mp.run(self.cfg(base_folder=os.path.join(self.d, 'no')), None, self.start)
        self.assertEqual((n, err), (0, True))

    def test_unmap(self):
        dev = FakeDevices({'A': ['\\??\\' + os.path.join(self.d, 'A')],
                           'Q': ['\\??\\C:\\altrove\\Q'],
                           'C': ['\\Device\\HarddiskVolume3']})
        out = mp.unmap_drives(dev, self.cfg())
        self.assertEqual(len(out), 1)
        self.assertEqual(dev.devices['A'], [])
        self.assertEqual(dev.devices['Q'], ['\\??\\C:\\altrove\\Q'])
        self.assertEqual(dev.devices['C'], ['\\Device\\HarddiskVolume3'])


class TestFreeLetter(Base):
    DISK = '\\Device\\HarddiskVolume3'

    def go(self, dev, **kw):
        self.started = []
        n, lines, err = mp.run(self.cfg(use_subst=True, use_free_letter=True, **kw), dev, self.start)
        return [cwd for _p, cwd in self.started], lines, err

    def target(self, letter):
        return ['\\??\\' + os.path.join(self.d, letter)]

    def test_own_letter_when_free(self):
        self.ppp('A')
        self.assertEqual(self.go(FakeDevices())[0], ['A:\\'])

    def test_busy_letters_go_back_from_z(self):
        for x in 'CNP':
            self.ppp(x)
        dev = FakeDevices({'C': [self.DISK], 'N': [self.DISK], 'Y': [self.DISK]})
        used, lines, err = self.go(dev)
        self.assertEqual((used, err), (['Z:\\', 'X:\\', 'P:\\'], False))
        self.assertEqual(dev.devices['C'], [self.DISK])
        self.assertEqual(dev.devices['Z'], self.target('C'))
        self.assertTrue(any('da Z:\\ (C: impegnata, collegata)' in x for x in lines), lines)

    def test_second_run_reuses_the_letter(self):
        self.ppp('C')
        self.ppp('N')
        dev = FakeDevices({'C': [self.DISK], 'N': [self.DISK]})
        first = self.go(dev)[0]
        before = {k: list(v) for k, v in dev.devices.items()}
        self.assertEqual(self.go(dev)[0], first)
        self.assertEqual({k: v for k, v in dev.devices.items()}, before)

    def test_other_subst_is_left_alone(self):
        self.ppp('B')
        dev = FakeDevices({'B': ['\\??\\C:\\altrove\\B']})
        self.assertEqual(self.go(dev)[0], ['Z:\\'])
        self.assertEqual(dev.devices['B'], ['\\??\\C:\\altrove\\B'])

    def test_skips_other_suites_and_remembered_drives(self):
        self.ppp('C')
        self.ppp('Z')
        dev = FakeDevices({'C': [self.DISK]}, remembered={'Y'})
        self.assertEqual(self.go(dev)[0], ['X:\\', 'Z:\\'])

    def test_no_free_letter(self):
        self.ppp('C')
        dev = FakeDevices({x: [self.DISK] for x in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'})
        used, lines, err = self.go(dev)
        self.assertEqual((used, err), ([os.path.join(self.d, 'C')], True))
        self.assertTrue(any('nessuna lettera libera' in x for x in lines), lines)

    def test_ignored_without_subst(self):
        self.ppp('C')
        n, lines, err = mp.run(self.cfg(use_free_letter=True), None, self.start)
        self.assertEqual((n, err, self.started[0][1]), (1, False, os.path.join(self.d, 'C')))

    def test_remove(self):
        self.ppp('C')
        dev = FakeDevices({'C': [self.DISK]})
        self.go(dev)
        self.assertEqual(len(mp.unmap_drives(dev, self.cfg())), 1)
        self.assertEqual((dev.devices['Z'], dev.devices['C']), ([], [self.DISK]))

    def test_ini_and_command_line(self):
        ini = os.path.join(self.d, 'py-MultiPack.ini')
        self.assertFalse(mp.load_config(ini, self.d).use_free_letter)
        with open(ini, 'w', encoding='utf-8') as f:
            f.write('[MultiPack]\nUseFreeLetter=true\n')
        self.assertTrue(mp.load_config(ini, self.d).use_free_letter)
        self.assertEqual([mp.parse(a).free_letter for a in ([], ['--free-letter'], ['--no-free-letter'])],
                         [None, True, False])


class TestDosDevices(unittest.TestCase):
    def test_query_real(self):
        dev = mp.DosDevices()
        sysdrive = os.environ.get('SystemDrive', 'C:')[0]
        self.assertTrue(dev.query(sysdrive))
        self.assertIsNone(mp.subst_target(dev.query(sysdrive)))
        self.assertEqual(mp.subst_target('\\??\\C:\\X'), 'C:\\X')
        self.assertIsInstance(dev.remembered(), set)


if __name__ == '__main__':
    unittest.main()
