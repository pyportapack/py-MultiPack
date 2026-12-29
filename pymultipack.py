# -*- coding: utf-8 -*-
# ------------------------------------------------------------------------------
#
#        py-MultiPack 1.2 - Multi-instance launcher for py-PortaPack suites
#
# ------------------------------------------------------------------------------
#
#  Avvia insieme piu' suite portatili che stanno in sottocartelle di una sola
#  lettera di una cartella base (per esempio C:\X-Software\A, B, D, O), con o
#  senza unita' virtuali (subst): la cartella A diventa l'unita' A:\.
#
#  Riconosce sia la struttura py-PortaPack sia quella winPenPack:
#    <lettera>\py-PortaPack\  +  menu py-PortaPack     (prioritaria)
#    <lettera>\winPenPack\    +  py-PortaPack.exe o winPenPackNet.exe
#  Se ci sono entrambi i menu parte py-PortaPack.exe (MenuPriority nell'INI).
#
#  Nato come rifacimento in Python di uno script batch personale
#  (winPenPack(s)_launcher_DS.cmd); non deriva da winPenPack.
#
#  Il programma e' distribuito "bytecoded": build.bat lo compila con
#  PyInstaller in un unico .exe che contiene solo bytecode Python (.pyc).
#
#  Progetto ...... py-MultiPack (https://github.com/pyportapack/py-MultiPack)
#  Suite ......... py-PortaPack (https://pyportapack.github.io/)
#  Licenza ....... GNU General Public License v3 o successiva
#
# ------------------------------------------------------------------------------

from __future__ import annotations

import argparse
import configparser
import ctypes
import os
import string
import sys
import winreg
from dataclasses import dataclass, field

PY_MULTIPACK_VERSION = '1.2'
APP_NAME = 'py-MultiPack'

# Strutture riconosciute: cartella dati della suite e chiave dell'INI con gli
# exe del menu da cercare nella cartella della lettera.
STRUCTURES = (
    ('py-PortaPack', 'PyPortaPackExe'),
    ('winPenPack', 'WinPenPackExe'),
)
PY = 'py-PortaPack'
WPP = 'winPenPack'

# Coppie (cartella dati, menu) da provare, in ordine, secondo MenuPriority.
# Il menu py-PortaPack funziona anche con la struttura winPenPack; il menu
# winPenPack solo con la sua.
CANDIDATES = {
    PY: ((PY, PY), (WPP, PY), (WPP, WPP)),
    WPP: ((WPP, WPP), (PY, PY), (WPP, PY)),
}

DEFAULT_INI = """\
; py-MultiPack - avvio di piu' suite py-PortaPack / winPenPack
; https://github.com/pyportapack/py-MultiPack

[MultiPack]
; Cartella che contiene le sottocartelle di una lettera (A, B, D, ...).
; Vuota = la cartella di py-MultiPack.exe; un percorso relativo parte da li'.
BaseFolder=

; Lettere da avviare, nell'ordine (es. "A B D O"). Vuota = tutte le
; sottocartelle di una lettera che contengono una suite py-PortaPack o
; winPenPack, in ordine alfabetico.
Instances=

; Lettere da non avviare mai (es. "T").
Exclude=

; true: ogni cartella diventa un'unita' virtuale (subst), es. A -> A:\\, e il
; menu parte da li'. Le unita' restano attive anche dopo la chiusura.
; false: il menu parte direttamente dalla cartella.
UseSubst=false

; Vale solo con le unita' virtuali. true: se la lettera della cartella e' gia'
; impegnata (un disco, un'unita' di rete o un subst di un'altra cartella) usa
; la prima libera partendo da Z e andando indietro (Z, Y, X, ...).
; false: un subst di un'altra cartella viene sostituito; se la lettera e' un
; disco il menu parte dalla cartella.
UseFreeLetter=false

; true: alla fine mostra il riepilogo. Gli errori, e il caso in cui non parte
; niente, vengono mostrati sempre.
ShowSummary=false

; Exe del menu da cercare in ogni cartella, in ordine (separati da ";").
PyPortaPackExe=py-PortaPack.exe
WinPenPackExe=winPenPackNet.exe

; Facoltativa. Menu da preferire se in una cartella ci sono sia
; py-PortaPack.exe sia winPenPackNet.exe: senza questa chiave parte
; py-PortaPack.exe; togliere il ";" per preferire winPenPackNet.exe.
;MenuPriority=winPenPack
"""

TRUE_VALUES = ('1', 'true', 'yes', 'si', 'on')


# ------------------------------------------------------------------------------
#  Configurazione
# ------------------------------------------------------------------------------

@dataclass
class Config:
    base_folder: str
    instances: list[str] = field(default_factory=list)
    exclude: list[str] = field(default_factory=list)
    use_subst: bool = False
    use_free_letter: bool = False
    show_summary: bool = False
    exes: dict[str, list[str]] = field(default_factory=dict)
    priority: str = PY


def letters(value: str) -> list[str]:
    """'A B,d;O' -> ['A', 'B', 'D', 'O'] (senza doppioni, ordine mantenuto)."""
    out = []
    for tok in value.replace(',', ' ').replace(';', ' ').split():
        tok = tok.strip().rstrip(':\\').upper()
        if tok and tok not in out:
            out.append(tok)
    return out


def exe_list(value: str) -> list[str]:
    return [x.strip() for x in value.split(';') if x.strip()]


def program_dir() -> str:
    if getattr(sys, 'frozen', False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def ini_path(prog_dir: str) -> str:
    name = os.path.splitext(os.path.basename(sys.executable if getattr(sys, 'frozen', False) else APP_NAME))[0]
    return os.path.join(prog_dir, name + '.ini')


def create_ini(path: str) -> tuple[bool, str]:
    """Scrive l'INI con i valori predefiniti; uno gia' presente non si tocca."""
    if os.path.exists(path):
        return False, 'L\'INI esiste gia\', non l\'ho modificato:\n%s' % path
    try:
        with open(path, 'w', encoding='utf-8', newline='\r\n') as f:
            f.write(DEFAULT_INI)
    except OSError as e:
        return False, 'Impossibile creare l\'INI:\n%s\n%s' % (path, e)
    return True, 'INI creato:\n%s' % path


def load_config(path: str, prog_dir: str) -> Config:
    """Legge l'INI, se c'e'; le chiavi mancanti (o tutto l'INI) prendono i
    valori predefiniti. L'INI non viene creato: serve --create-ini."""
    cp = configparser.ConfigParser(interpolation=None)
    cp.optionxform = str
    cp.read_string(DEFAULT_INI)
    if os.path.isfile(path):
        with open(path, encoding='utf-8-sig') as f:
            cp.read_file(f)
    s = cp['MultiPack']
    base = s.get('BaseFolder', '').strip().strip('"')
    base = os.path.normpath(os.path.join(prog_dir, os.path.expandvars(base))) if base else prog_dir
    return Config(
        base_folder=base,
        instances=letters(s.get('Instances', '')),
        exclude=letters(s.get('Exclude', '')),
        use_subst=s.get('UseSubst', 'false').strip().lower() in TRUE_VALUES,
        use_free_letter=s.get('UseFreeLetter', 'false').strip().lower() in TRUE_VALUES,
        show_summary=s.get('ShowSummary', 'false').strip().lower() in TRUE_VALUES,
        exes={d: exe_list(s.get(k, '')) for d, k in STRUCTURES},
        priority=menu_priority(s.get('MenuPriority', '')),
    )


def menu_priority(value: str) -> str:
    """'winPenPack' (o 'wpp', 'winPenPackNet') -> winPenPack; altrimenti py-PortaPack."""
    v = value.strip().lower()
    return WPP if v in ('winpenpack', 'wpp', 'winpenpacknet', 'winpenpacknet.exe') else PY


# ------------------------------------------------------------------------------
#  Rilevamento delle suite
# ------------------------------------------------------------------------------

@dataclass
class Suite:
    letter: str
    folder: str
    kind: str | None = None     # 'py-PortaPack' / 'winPenPack' / None
    exe: str | None = None      # nome dell'exe del menu (relativo alla cartella)
    note: str = ''


def detect(folder: str, exes: dict[str, list[str]],
           priority: str = PY) -> tuple[str | None, str | None, str]:
    """Struttura e exe del menu nella cartella di una lettera.
    Con priority py-PortaPack (predefinita) il menu py-PortaPack vince anche
    nella struttura winPenPack, se c'e' anche winPenPackNet.exe; con
    winPenPack vince winPenPackNet.exe. Se manca un menu si prova il successivo."""
    found = [d for d, _k in STRUCTURES if os.path.isdir(os.path.join(folder, d))]
    for data_dir, menu in CANDIDATES.get(priority, CANDIDATES[PY]):
        if data_dir not in found:
            continue
        for exe in exes.get(menu, []):
            if os.path.isfile(os.path.join(folder, exe)):
                return data_dir, exe, ''
    if found:
        wanted = []
        for data_dir, menu in CANDIDATES.get(priority, CANDIDATES[PY]):
            if data_dir in found:
                wanted += [e for e in exes.get(menu, []) if e not in wanted]
        return None, None, 'struttura %s senza il suo menu (%s)' % (' e '.join(found), '; '.join(wanted))
    return None, None, 'nessuna struttura py-PortaPack o winPenPack'


def find_suites(cfg: Config) -> list[Suite]:
    """Le cartelle di una lettera da considerare, con l'esito del rilevamento."""
    try:
        names = {n.upper(): n for n in os.listdir(cfg.base_folder)
                 if len(n) == 1 and n.upper() in string.ascii_uppercase
                 and os.path.isdir(os.path.join(cfg.base_folder, n))}
    except OSError:
        names = {}
    if cfg.instances:
        order = cfg.instances
    else:
        order = sorted(names)
    out = []
    for letter in order:
        if letter in cfg.exclude:
            continue
        if len(letter) != 1 or letter not in string.ascii_uppercase:
            out.append(Suite(letter, os.path.join(cfg.base_folder, letter), note='non e\' una lettera'))
            continue
        if letter not in names:
            out.append(Suite(letter, os.path.join(cfg.base_folder, letter), note='cartella non trovata'))
            continue
        folder = os.path.join(cfg.base_folder, names[letter])
        kind, exe, note = detect(folder, cfg.exes, cfg.priority)
        out.append(Suite(letter, folder, kind, exe, note))
    return out


# ------------------------------------------------------------------------------
#  Unita' virtuali (come subst, con DefineDosDevice)
# ------------------------------------------------------------------------------

DDD_REMOVE_DEFINITION = 0x2


class DosDevices:
    """Accesso alle unita' di Windows; sostituibile nei test."""

    def __init__(self):
        self.k32 = ctypes.WinDLL('kernel32', use_last_error=True)

    def query(self, letter: str) -> str | None:
        """Destinazione di 'A:' (es. '\\??\\C:\\X-Software\\A' per un subst,
        '\\Device\\HarddiskVolume3' per un disco), None se non esiste."""
        buf = ctypes.create_unicode_buffer(1024)
        n = self.k32.QueryDosDeviceW(letter + ':', buf, len(buf))
        return buf.value if n else None

    def define(self, letter: str, target: str) -> bool:
        return bool(self.k32.DefineDosDeviceW(0, letter + ':', target))

    def remove(self, letter: str) -> bool:
        return bool(self.k32.DefineDosDeviceW(DDD_REMOVE_DEFINITION, letter + ':', None))

    def remembered(self) -> set[str]:
        """Lettere delle unita' di rete memorizzate, anche se ora scollegate:
        Windows le ricollega, quindi non sono davvero libere."""
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Network') as key:
                names = [winreg.EnumKey(key, i) for i in range(winreg.QueryInfoKey(key)[0])]
        except OSError:
            return set()
        return {n.upper() for n in names if len(n) == 1}


def subst_target(device: str | None) -> str | None:
    """Cartella di un'unita' subst ('\\??\\C:\\X' -> 'C:\\X'), None se non e' subst."""
    if device and device.startswith('\\??\\'):
        return device[4:]
    return None


def same_path(a: str, b: str) -> bool:
    return os.path.normcase(os.path.normpath(a)) == os.path.normcase(os.path.normpath(b))


def map_drive(dev: DosDevices, letter: str, folder: str) -> tuple[bool, str]:
    """Collega letter: a folder. Un subst precedente della stessa lettera viene
    tolto (come 'subst X: /d' nello script originale); un disco vero no."""
    current = dev.query(letter)
    if current is not None:
        target = subst_target(current)
        if target is None:
            return False, 'l\'unita\' %s: esiste gia\' (non e\' un subst)' % letter
        if same_path(target, folder):
            return True, 'gia\' collegata'
        while subst_target(dev.query(letter)) is not None:
            if not dev.remove(letter):
                return False, 'impossibile togliere il subst precedente di %s:' % letter
    if not dev.define(letter, folder):
        return False, 'impossibile creare l\'unita\' %s:' % letter
    return True, 'collegata'


def free_letter(dev: DosDevices, reserved: set[str]) -> str | None:
    """Prima lettera libera da Z ad A, escluse quelle in reserved."""
    for letter in reversed(string.ascii_uppercase):
        if letter not in reserved and dev.query(letter) is None:
            return letter
    return None


def assign_drive(dev: DosDevices, letter: str, folder: str,
                 reserved: set[str]) -> tuple[str | None, str]:
    """Collega folder alla sua lettera o, se e' impegnata, alla prima libera
    (UseFreeLetter). Un subst di un'altra cartella non viene toccato. Una
    lettera gia' assegnata alla cartella in un avvio precedente si riusa.
    Restituisce la lettera usata (None se nessuna) e il messaggio."""
    current = dev.query(letter)
    target = subst_target(current)
    if current is None or (target and same_path(target, folder)):
        ok, msg = map_drive(dev, letter, folder)
        return (letter if ok else None), msg
    busy = '%s: impegnata' % letter
    for other in reversed(string.ascii_uppercase):
        target = subst_target(dev.query(other))
        if target and same_path(target, folder):
            return other, '%s, gia\' collegata' % busy
    other = free_letter(dev, reserved | dev.remembered())
    if other is None:
        return None, '%s e nessuna lettera libera' % busy
    ok, msg = map_drive(dev, other, folder)
    return (other if ok else None), '%s, %s' % (busy, msg)


def unmap_drives(dev: DosDevices, cfg: Config) -> list[str]:
    """Toglie le unita' subst delle lettere che puntano dentro la cartella base."""
    out = []
    for letter in string.ascii_uppercase:
        target = subst_target(dev.query(letter))
        if target and same_path(os.path.dirname(target.rstrip('\\')), cfg.base_folder):
            while subst_target(dev.query(letter)) is not None and dev.remove(letter):
                pass
            out.append('%s: tolta (%s)' % (letter, target))
    return out


# ------------------------------------------------------------------------------
#  Avvio
# ------------------------------------------------------------------------------

def start_program(path: str, cwd: str) -> None:
    os.startfile(path, cwd=cwd)


def run(cfg: Config, dev: DosDevices | None = None, start=start_program) -> tuple[int, list[str], bool]:
    """Avvia le suite. Restituisce (quante avviate, righe del riepilogo, errori)."""
    lines, errors, launched = [], False, 0
    if not os.path.isdir(cfg.base_folder):
        return 0, ['Cartella base non trovata: %s' % cfg.base_folder], True
    lines.append('Cartella base: %s' % cfg.base_folder)
    lines.append('Modalita\': %s' % ('con unita\' virtuali (subst)' if cfg.use_subst else 'cartelle dirette'))
    suites = find_suites(cfg)
    # Le lettere delle suite da avviare non si danno a un'altra cartella.
    reserved = {s.letter for s in suites if s.exe}
    for s in suites:
        if not s.exe:
            lines.append('[SALTATA] %s: %s' % (s.letter, s.note))
            continue
        folder, how = s.folder, ''
        if cfg.use_subst:
            if cfg.use_free_letter:
                drive, msg = assign_drive(dev, s.letter, s.folder, reserved)
            else:
                ok, msg = map_drive(dev, s.letter, s.folder)
                drive = s.letter if ok else None
            if drive:
                folder, how = drive + ':\\', ' da %s:\\ (%s)' % (drive, msg)
            else:
                errors = True
                how = ' dalla cartella (%s)' % msg
        try:
            start(os.path.join(folder, s.exe), folder)
        except OSError as e:
            errors = True
            lines.append('[ERRORE] %s: %s non avviato (%s)' % (s.letter, s.exe, e.strerror or e))
            continue
        launched += 1
        lines.append('[OK] %s: %s, %s%s' % (s.letter, s.kind, s.exe, how))
    lines.append('Avviate %d suite.' % launched)
    return launched, lines, errors


def message_box(text: str, error: bool = False) -> None:
    flags = 0x10 if error else 0x40  # MB_ICONERROR / MB_ICONINFORMATION
    try:
        ctypes.windll.user32.MessageBoxW(None, text, '%s %s' % (APP_NAME, PY_MULTIPACK_VERSION), flags)
    except (AttributeError, OSError):
        print(text)


def parse(argv):
    p = argparse.ArgumentParser(prog=APP_NAME, description='Avvia le suite py-PortaPack / winPenPack '
                                'nelle sottocartelle di una lettera.')
    m = p.add_mutually_exclusive_group()
    m.add_argument('--subst', dest='subst', action='store_true', default=None, help='usa le unita\' virtuali')
    m.add_argument('--no-subst', dest='subst', action='store_false', help='parte dalle cartelle')
    m = p.add_mutually_exclusive_group()
    m.add_argument('--free-letter', dest='free_letter', action='store_true', default=None,
                   help='con le unita\' virtuali: se la lettera e\' impegnata usa la prima libera da Z indietro')
    m.add_argument('--no-free-letter', dest='free_letter', action='store_false',
                   help='usa solo la lettera della cartella')
    p.add_argument('--remove', action='store_true', help='toglie le unita\' virtuali della cartella base ed esce')
    p.add_argument('--list', action='store_true', help='mostra cosa verrebbe avviato, senza avviare')
    p.add_argument('--summary', action='store_true', help='mostra il riepilogo alla fine')
    p.add_argument('--create-ini', action='store_true',
                   help='crea l\'INI con i valori predefiniti accanto all\'exe ed esce')
    p.add_argument('--version', action='version', version='%s %s' % (APP_NAME, PY_MULTIPACK_VERSION))
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    prog = program_dir()
    if args.create_ini:
        ok, text = create_ini(ini_path(prog))
        message_box(text, error=not ok)
        return 0 if ok else 1
    cfg = load_config(ini_path(prog), prog)
    if args.subst is not None:
        cfg.use_subst = args.subst
    if args.free_letter is not None:
        cfg.use_free_letter = args.free_letter
    if args.remove:
        removed = unmap_drives(DosDevices(), cfg)
        message_box('\n'.join(removed) if removed else 'Nessuna unita\' virtuale da togliere.')
        return 0
    if args.list:
        rows = ['%s: %s' % (s.letter, ('%s, %s' % (s.kind, s.exe)) if s.exe else s.note) for s in find_suites(cfg)]
        message_box('Cartella base: %s\n\n%s' % (cfg.base_folder, '\n'.join(rows) or 'nessuna cartella di una lettera'))
        return 0
    launched, lines, errors = run(cfg, DosDevices() if cfg.use_subst else None)
    if errors or launched == 0 or cfg.show_summary or args.summary:
        message_box('\n'.join(lines), error=errors or launched == 0)
    return 0 if launched and not errors else 1


if __name__ == '__main__':
    sys.exit(main())
