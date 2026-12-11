# Changelog

## 1.0.1 (non ancora rilasciata)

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
