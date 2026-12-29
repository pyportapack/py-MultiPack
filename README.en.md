# py-MultiPack 1.2

<p align="center"><b>Programmi portatili per Windows 10/11 a 64 bit</b><br>
<i>Portable programs for 64-bit Windows 10/11</i></p>

<p align="center"><a href="https://pyportapack.github.io/"><img src="https://raw.githubusercontent.com/pyportapack/py-PortaPack/main/alternative-icons/viola_pack.svg" width="96" alt="Sito di py-PortaPack"><br><b>pyportapack.github.io</b></a><br>il sito: i pack, i programmi e i download<br><i>the website: packs, programs and downloads</i></p>

<table align="center">
  <tr>
    <td align="center" valign="top" width="20%"><a href="https://github.com/pyportapack/py-PortaPack"><img src="https://raw.githubusercontent.com/pyportapack/py-PortaPack/main/alternative-icons/azzurro_py-PortaPack.svg" width="80" alt="py-PortaPack"><br><b>py-PortaPack</b></a><br>la suite portabile e il suo menu, nato come clone Python del menu di winPenPack<br><i>the portable suite and its menu, which started as a Python clone of the winPenPack menu</i></td>
    <td align="center" valign="top" width="20%"><a href="https://github.com/pyportapack/py-Launch"><img src="https://raw.githubusercontent.com/pyportapack/py-PortaPack/main/alternative-icons/verde_O.svg" width="80" alt="py-Launch"><br><b>py-Launch</b></a><br>il launcher che rende portatile un programma<br><i>the launcher that makes a program portable</i></td>
    <td align="center" valign="top" width="20%"><a href="https://github.com/pyportapack/py-Software"><img src="https://raw.githubusercontent.com/pyportapack/py-PortaPack/main/alternative-icons/arancio_B.svg" width="80" alt="py-Software"><br><b>py-Software</b></a><br>i progetti dei launcher, uno per programma<br><i>launcher projects, one per program</i></td>
    <td align="center" valign="top" width="20%"><a href="https://github.com/pyportapack/py-MultiPack"><img src="https://raw.githubusercontent.com/pyportapack/py-PortaPack/main/alternative-icons/rosso_D.svg" width="80" alt="py-MultiPack"><br><b>py-MultiPack</b></a><br>avvia insieme più suite, con o senza unità virtuali<br><i>starts several suites together, with or without virtual drives</i></td>
    <td align="center" valign="top" width="20%"><a href="https://sourceforge.net/projects/py-portapack/files/"><img src="https://raw.githubusercontent.com/pyportapack/py-PortaPack/main/alternative-icons/blu_S.svg" width="80" alt="Download"><br><b>Download</b></a><br>i pacchetti pronti su SourceForge<br><i>ready-made packages on SourceForge</i></td>
  </tr>
</table>

Ogni programma si avvia da una sua cartella, anche su una chiavetta USB, e tiene
lì impostazioni, profilo e dati, senza installazione. I launcher `py-<Nome>.exe`
sono compilati con py-Launch, nato come clone Python di X-Launcher 1.5.4;
py-PortaPack Menu, nato come clone Python del menu di winPenPack, li raccoglie e
li avvia;
py-MultiPack avvia insieme più suite tenute una accanto all'altra.

*Each program starts from its own folder, even on a USB stick, and keeps its
settings, profile and data there, without installation. The `py-<Name>.exe`
launchers are built with py-Launch, which started as a Python clone of X-Launcher
1.5.4; py-PortaPack Menu, which started as a Python clone of the winPenPack
menu, gathers and starts them; py-MultiPack starts several side-by-side suites together.*

> py-Launch e py-PortaPack nascono come cloni Python indipendenti di X-Launcher e
> del menu di winPenPack (winPenPack Net Menu), basati sul lavoro del progetto
> [winPenPack](http://www.winpenpack.com/) (Danilo Leggieri, Gabriele
> Tittonel, Roberto Bragaglia e winPenPack Development Team). Non sono prodotti
> ufficiali di winPenPack. Di Daniele Lolli (UncleDan) feat. Claude Code,
> verificato con test automatici.
>
> *py-Launch and py-PortaPack started as independent Python clones of X-Launcher
> and of the winPenPack menu (winPenPack Net Menu), based on the work of the
> winPenPack project. They are not official winPenPack products. By Daniele
> Lolli (UncleDan) feat. Claude Code, checked with automated tests.*

---

**py-MultiPack** — *Multi-instance launcher for py-PortaPack suites, with
optional virtual drives.* Starts together several py-PortaPack or winPenPack
portable suites kept in one-letter subfolders of a base folder, with or without
virtual drives. · [Versione italiana](README.md)

## What it is

If you keep several portable suites side by side, for example
`C:\X-Software\A\`, `B\`, `D\`, `O\`, `py-MultiPack.exe` in the base folder
starts them all with a double click. With virtual drives each folder becomes a
drive (`A` → `A:\`) and the menu starts from there, as if each suite were on its
own USB stick.

It is a Python rewrite of a personal batch script: winPenPack had no such
program.

## How suites are found

Every **one-letter** subfolder of the base folder is a candidate. Inside each one
it looks, in this order, for:

| Structure | Data folder | Menu started |
|---|---|---|
| py-PortaPack | `<letter>\py-PortaPack\` | `py-PortaPack.exe` |
| winPenPack | `<letter>\winPenPack\` | `py-PortaPack.exe` if present, otherwise `winPenPackNet.exe` |

A folder with both structures uses py-PortaPack; if its menu is missing it tries
winPenPack. Folders without a structure are skipped.

If a folder contains both `py-PortaPack.exe` and `winPenPackNet.exe`,
`py-PortaPack.exe` is always started, even with the winPenPack structure. To
prefer `winPenPackNet.exe`, set `MenuPriority=winPenPack` in the INI.

## Configuration

The INI is optional: without `py-MultiPack.ini` next to the exe the defaults
apply, and a missing key takes its default value. To create it with all the
defaults and comments: `py-MultiPack.exe --create-ini` (an existing INI is left
untouched).

| Key | Default | Meaning |
|---|---|---|
| `BaseFolder` | empty | folder with the one-letter subfolders; empty = the exe's folder |
| `Instances` | empty | letters to start, in order (`A B D O`); empty = all found |
| `Exclude` | empty | letters never to start (`T`) |
| `UseSubst` | `false` | `true` = virtual drives (subst) |
| `UseFreeLetter` | `false` | virtual drives only: `true` = if the folder's letter is taken, use the first free one from Z backwards |
| `ShowSummary` | `false` | summary at the end; errors and "nothing started" are always shown |
| `PyPortaPackExe` | `py-PortaPack.exe` | py-PortaPack menu exe, alternatives separated by `;` |
| `WinPenPackExe` | `winPenPackNet.exe` | winPenPack menu exe |
| `MenuPriority` | absent | optional: without the key `py-PortaPack.exe` is started; `winPenPack` = prefer `winPenPackNet.exe` |

Virtual drives stay active after it exits, as with `subst`. A letter that is
already a real drive is left alone: that suite starts from its folder. Drives
created by a program run as administrator are not seen by normal programs, and
vice versa (as with `subst`).

With `UseFreeLetter=true` a suite whose letter is taken gets the first free
letter from Z backwards (Z, Y, X, ...) instead, even when its own letter is a
`subst` of another folder, which is left alone; without the option that `subst`
is replaced. Later runs reuse the letter already assigned.

## Command line

| Option | Effect |
|---|---|
| `--subst` / `--no-subst` | force the mode, ignoring `UseSubst` |
| `--free-letter` / `--no-free-letter` | with virtual drives: use the first free letter or not, ignoring `UseFreeLetter` |
| `--list` | show what would be started, without starting it |
| `--create-ini` | create `py-MultiPack.ini` with the defaults and exit (never overwrites) |
| `--summary` | show the summary at the end |
| `--remove` | remove the virtual drives pointing into the base folder and exit |
| `--version` | version |

## Build

Requires Windows 10/11 and 64-bit Python 3.14:

```
build.bat                  dist\py-MultiPack.exe with the rosso_D icon
build.bat verde_O          with alternative-icons\verde_O.ico
```

`build.bat` creates a virtual environment, runs the tests
(`python -m unittest discover -s tests`) and builds with PyInstaller a single
exe containing only bytecode.

The GitHub release is created from Actions → Release → Run workflow: it builds,
runs the tests and attaches `py-MultiPack_<version>.zip` with the exe, the
default INI, ReadMe and sources.

## Licence

GNU General Public License v3 or later (see `LICENSE`).
