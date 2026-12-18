# Changelog

## 1.1.1 (2026-12-18)

- Icona predefinita `rosso_D` (prima `blu_S`), il nuovo colore di py-MultiPack
  nel codice colori dei progetti; `blu_S` resta in `alternative-icons\`.
- README: nella testata comune py-MultiPack ha `rosso_D` e Download `blu_S`.

## 1.1 (2026-12-14)

- Se in una cartella ci sono sia `py-PortaPack.exe` sia `winPenPackNet.exe` parte
  `py-PortaPack.exe`, anche con la struttura winPenPack (prima partiva
  `winPenPackNet.exe`).
- Nuova chiave facoltativa `MenuPriority` nell'INI: senza la chiave (o senza
  INI) parte `py-PortaPack.exe`; con `MenuPriority=winPenPack` parte
  `winPenPackNet.exe`. Nell'INI creato con `--create-ini` è commentata.
- L'INI è facoltativo e non viene più creato al primo avvio: senza INI valgono
  i valori predefiniti. Nuova opzione `--create-ini` per crearlo (non
  sovrascrive un INI già presente).

## 1.0.1 (2026-12-11)

- Icone, codice colori dei progetti: la chiavetta azzurra originale si chiama
  `azzurro_py-PortaPack` (prima `originale`). L'icona predefinita resta `blu_S`,
  il colore di py-MultiPack; in `alternative-icons\` ci sono tutte le icone.

## 1.0 (2026-12-11)

- Prima versione. Rifacimento in Python dello script batch personale
  `winPenPack(s)_launcher_DS.cmd`.
- Rileva da solo le suite nelle sottocartelle di una lettera, con struttura
  py-PortaPack (prioritaria) o winPenPack.
- Unità virtuali facoltative (`UseSubst`, `--subst` / `--no-subst`), `--list`,
  `--summary`, `--remove`.
- Exe unico con icona `blu_S`; tutte le icone sono in `alternative-icons\`.
- Release GitHub con il workflow `Release` (lancio manuale): compila, esegue i
  test e allega `py-MultiPack_<versione>.zip` (exe, INI, ReadMe, sorgenti).
