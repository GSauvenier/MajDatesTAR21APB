#!/usr/bin/env python3
# coding: utf-8
"""
Met à jour la date si prix public = 0 (champ 13).
Enregistre dans un fichier .log les lignes où prix public ≠ 0 :
  - numéro de ligne
  - CNK (champ 2)
  - Date de validité (champ 3)
  - Prix public en euros
"""

import argparse
from pathlib import Path

# Constantes de positions/longueurs
DATE_START, DATE_LEN = 12, 8
PRICE_START, PRICE_LEN = 66, 9
CNK_START, CNK_LEN = 5, 7
RECORD_TOTAL_LEN = 139
NEW_DATE = "20250901"
ZERO_PRICE = "0" * PRICE_LEN  # "000000000" => 0,00 €

def process_line(line: str, line_num: int, log_fh) -> tuple[str, bool]:
    """Retourne (ligne_modifiée, a_modifié: bool)."""
    if not line.rstrip("\n"):
        return line, False

    core = line.rstrip("\n")
    if len(core) < RECORD_TOTAL_LEN:
        core = core.ljust(RECORD_TOTAL_LEN)

    cnk = core[CNK_START:CNK_START + CNK_LEN]
    date_valid = core[DATE_START:DATE_START + DATE_LEN]
    price_raw = core[PRICE_START:PRICE_START + PRICE_LEN]

    if price_raw == ZERO_PRICE:
        # Remplacer la date si prix=0
        core = core[:DATE_START] + NEW_DATE + core[DATE_START + DATE_LEN:]
        changed = True
    else:
        changed = False
        # Conversion en euros (2 décimales implicites)
        price_eur = f"{int(price_raw)/100:.2f}"
        log_fh.write(f"Ligne {line_num:6d} | CNK: {cnk} | Date: {date_valid} | Prix public: {price_eur} €\n")

    end = "\n" if line.endswith("\n") else ""
    return core + end, changed

def main():
    ap = argparse.ArgumentParser(description="Met à jour la date si prix public = 0, log les autres.")
    ap.add_argument("input", help="Fichier source (texte à largeur fixe)")
    ap.add_argument("-o", "--output", help="Fichier de sortie (par défaut: suffixe .out)")
    ap.add_argument("--log", help="Fichier log des prix ≠ 0 (par défaut: suffixe .log)")
    ap.add_argument("--inplace", action="store_true", help="Écrit directement dans le fichier d'entrée")
    args = ap.parse_args()

    in_path = Path(args.input)
    if not in_path.exists():
        raise SystemExit(f"Fichier introuvable: {in_path}")

    if args.inplace:
        out_path = in_path
        tmp_path = in_path.with_suffix(in_path.suffix + ".tmp")
    else:
        out_path = Path(args.output) if args.output else in_path.with_suffix(in_path.suffix + ".out")
        tmp_path = out_path

    log_path = Path(args.log) if args.log else in_path.with_suffix(".log")

    modified = 0
    total = 0

    with in_path.open("r", encoding="utf-8", newline="") as fin, \
         tmp_path.open("w", encoding="utf-8", newline="") as fout, \
         log_path.open("w", encoding="utf-8") as flog:

        flog.write("=== Lignes avec prix public ≠ 0 ===\n")

        for line_num, line in enumerate(fin, start=1):
            total += 1
            new_line, changed = process_line(line, line_num, flog)
            if changed:
                modified += 1
            fout.write(new_line)

    if args.inplace and tmp_path is in_path:
        pass
    elif args.inplace:
        tmp_path.replace(in_path)

    print("---- Résumé ----")
    print(f"Lignes lues : {total}")
    print(f"Lignes modifiées (prix public = 0) : {modified}")
    print(f"Sortie : {out_path.resolve()}")
    print(f"Log    : {log_path.resolve()}")

if __name__ == "__main__":
    main()
