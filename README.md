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
optional virtual drives.* Avvia insieme più suite portatili py-PortaPack o
winPenPack che stanno nelle sottocartelle di una sola lettera di una cartella
base, con o senza unità virtuali. · [English version](README.en.md)

## Cos'è

Chi tiene più suite portatili una accanto all'altra, per esempio

```
C:\X-Software\A\   C:\X-Software\B\   C:\X-Software\D\   C:\X-Software\O\
```

con `py-MultiPack.exe` nella cartella base le avvia tutte con un doppio clic.
Con le unità virtuali ogni cartella diventa un'unità (`A` → `A:\`) e il menu
parte da lì, come se ogni suite fosse su una sua chiavetta.

È il rifacimento in Python di uno script batch personale: in winPenPack non
c'era un programma del genere.

## Come trova le suite

Sono candidate tutte le sottocartelle **di una sola lettera** della cartella
base. Dentro ognuna cerca, in quest'ordine:

| Struttura | Cartella dati | Menu avviato |
|---|---|---|
| py-PortaPack | `<lettera>\py-PortaPack\` | `py-PortaPack.exe` |
| winPenPack | `<lettera>\winPenPack\` | `py-PortaPack.exe`, se c'è, altrimenti `winPenPackNet.exe` |

Una cartella con entrambe le strutture usa py-PortaPack; se manca il suo menu
prova winPenPack. Le cartelle senza struttura vengono saltate.

Se nella cartella ci sono sia `py-PortaPack.exe` sia `winPenPackNet.exe` parte
sempre `py-PortaPack.exe`, anche con la struttura winPenPack. Per preferire
`winPenPackNet.exe` si mette `MenuPriority=winPenPack` nell'INI.

## Configurazione

L'INI è facoltativo: senza `py-MultiPack.ini` accanto all'exe valgono i valori
predefiniti, e una chiave che manca prende il suo valore predefinito. Per crearlo
con tutti i valori predefiniti e i commenti: `py-MultiPack.exe --create-ini` (un
INI già presente non viene toccato).

| Chiave | Predefinito | Significato |
|---|---|---|
| `BaseFolder` | vuoto | cartella con le sottocartelle di una lettera; vuoto = quella dell'exe |
| `Instances` | vuoto | lettere da avviare, nell'ordine (`A B D O`); vuoto = tutte quelle trovate |
| `Exclude` | vuoto | lettere da non avviare mai (`T`) |
| `UseSubst` | `false` | `true` = unità virtuali (subst) |
| `UseFreeLetter` | `false` | solo con le unità virtuali: `true` = se la lettera della cartella è impegnata usa la prima libera partendo da Z e andando indietro |
| `ShowSummary` | `false` | riepilogo alla fine; errori e "nessuna suite avviata" si vedono sempre |
| `PyPortaPackExe` | `py-PortaPack.exe` | exe del menu py-PortaPack, alternative separate da `;` |
| `WinPenPackExe` | `winPenPackNet.exe` | exe del menu winPenPack |
| `MenuPriority` | assente | facoltativa: senza la chiave parte `py-PortaPack.exe`; `winPenPack` = preferisce `winPenPackNet.exe` |

Le unità virtuali restano attive anche dopo la chiusura, come con `subst`. Una
lettera che è già un disco vero non viene toccata: quella suite parte dalla
cartella. Con `UseFreeLetter=true` prende invece la prima lettera libera da Z
indietro (Z, Y, X, ...), anche quando la sua è un `subst` di un'altra cartella,
che resta com'è; senza l'opzione quel `subst` viene sostituito. Agli avvii
successivi si riusa la lettera già assegnata. Le unità create da un programma avviato come amministratore non si
vedono dai programmi normali, e viceversa (come `subst`).

## Riga di comando

| Opzione | Effetto |
|---|---|
| `--subst` / `--no-subst` | forza la modalità, ignorando `UseSubst` |
| `--free-letter` / `--no-free-letter` | con le unità virtuali: usa o no la prima lettera libera, ignorando `UseFreeLetter` |
| `--list` | mostra cosa verrebbe avviato, senza avviare |
| `--create-ini` | crea `py-MultiPack.ini` con i valori predefiniti ed esce (non sovrascrive) |
| `--summary` | mostra il riepilogo alla fine |
| `--remove` | toglie le unità virtuali che puntano alla cartella base ed esce |
| `--version` | versione |

## Compilazione

Serve Windows 10/11 e Python 3.14 a 64 bit:

```
build.bat                  dist\py-MultiPack.exe con l'icona rosso_D
build.bat verde_O          con alternative-icons\verde_O.ico
```

`build.bat` crea un ambiente virtuale, esegue i test
(`python -m unittest discover -s tests`) e compila con PyInstaller un unico exe
che contiene solo bytecode.

La release GitHub si crea da Actions → Release → Run workflow: compila, esegue
i test e allega `py-MultiPack_<versione>.zip` con exe, INI predefinito, ReadMe
e sorgenti.

## Licenza

GNU General Public License v3 o successiva (vedi `LICENSE`).
