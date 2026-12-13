#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Składa wspólny deck z wielu katalogów galerii (hits-index.csv + JPG).

Każdy film / bieg ma zwykle własny folder (np. wyniki/galeria-market).
Ten skrypt zbiera je do jednego katalogu decku, żeby panel pokazał wszystko naraz.

Użycie:
  python3 zloz-deck-galerii.py
  python3 zloz-deck-galerii.py --wyniki wyniki --deck wyniki/deck
  python3 zloz-deck-galerii.py --galeria wyniki/galeria-a --galeria wyniki/galeria-b

Python 3.6+.
"""
from __future__ import print_function

import argparse
import csv
import os
import re
import shutil
import sys


INDEX_NAME = 'hits-index.csv'
NOTES_NAME = 'oceny-ludzkie.csv'


def slug(name):
    s = re.sub(r'[^A-Za-z0-9._-]+', '_', name.strip())
    s = s.strip('._-') or 'galeria'
    return s[:48]


def find_galleries(root, deck_abs, explicit):
    found = []
    if explicit:
        for path in explicit:
            path = os.path.abspath(path)
            if os.path.isdir(path) and os.path.isfile(os.path.join(path, INDEX_NAME)):
                found.append(path)
            else:
                print('Pomijam (brak {0}): {1}'.format(INDEX_NAME, path), file=sys.stderr)
        return found

    root = os.path.abspath(root)
    if not os.path.isdir(root):
        return found
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if not os.path.isdir(path):
            continue
        if os.path.abspath(path) == deck_abs:
            continue
        if os.path.isfile(os.path.join(path, INDEX_NAME)):
            found.append(path)
    return found


def read_rows(path):
    if not os.path.isfile(path):
        return [], []
    with open(path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = [row for row in reader]
    return fieldnames, rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--wyniki', default='wyniki',
                   help='Katalog nadrzędny ze skanem podkatalogów galerii')
    p.add_argument('--deck', default='wyniki/deck',
                   help='Katalog wynikowy wspólnego decku')
    p.add_argument('--galeria', action='append', default=[],
                   help='Konkretny katalog galerii (można wielokrotnie); wyłącza auto-skan')
    p.add_argument('--clean', action='store_true',
                   help='Wyczyść katalog decku przed złożeniem')
    args = p.parse_args()

    deck = os.path.abspath(args.deck)
    galleries = find_galleries(args.wyniki, deck, args.galeria)
    if not galleries:
        print('Nie znaleziono galerii z {0}.'.format(INDEX_NAME), file=sys.stderr)
        print('Szukano w: {0}'.format(os.path.abspath(args.wyniki)), file=sys.stderr)
        return 1

    if args.clean and os.path.isdir(deck):
        shutil.rmtree(deck)
    if not os.path.isdir(deck):
        os.makedirs(deck)

    hit_fields = [
        'date', 'frame', 'session', 'detector',
        'w_kadrze', 'suma_id', 'odwiedziny_strefy', 'plik_obrazu',
        'width', 'height', 'jasnosc_srednia', 'max_box_h_frac',
        'galeria',
    ]
    note_fields = ['date', 'plik_obrazu', 'ocena_ludzka', 'notatka', 'galeria']
    all_hits = []
    all_notes = []
    used_names = set()
    copied = 0
    missing = 0

    for gal_path in galleries:
        gal_name = os.path.basename(gal_path.rstrip(os.sep))
        gal_slug = slug(gal_name)
        _, rows = read_rows(os.path.join(gal_path, INDEX_NAME))
        _, notes = read_rows(os.path.join(gal_path, NOTES_NAME))
        notes_by_file = {}
        for note in notes:
            notes_by_file[note.get('plik_obrazu', '')] = note

        print('Galeria: {0} ({1} hitów)'.format(gal_name, len(rows)))
        for row in rows:
            src_name = os.path.basename(row.get('plik_obrazu', '') or '')
            if not src_name:
                continue
            src_path = os.path.join(gal_path, src_name)
            new_name = '{0}__{1}'.format(gal_slug, src_name)
            # unikaj kolizji nazw przy dwóch folderach o tym samym slugu
            base, ext = os.path.splitext(new_name)
            n = 2
            while new_name in used_names:
                new_name = '{0}_{1}{2}'.format(base, n, ext)
                n += 1
            used_names.add(new_name)
            dst_path = os.path.join(deck, new_name)
            if os.path.isfile(src_path):
                shutil.copy2(src_path, dst_path)
                copied += 1
            else:
                missing += 1
                print('  brak pliku: {0}'.format(src_path), file=sys.stderr)

            out = dict(row)
            out['plik_obrazu'] = new_name
            out['galeria'] = gal_name
            all_hits.append(out)

            note = notes_by_file.get(src_name)
            if note:
                nout = dict(note)
                nout['plik_obrazu'] = new_name
                nout['galeria'] = gal_name
                all_notes.append(nout)

    # sortuj po dacie jeśli jest, inaczej zostaw kolejność skanowania
    def sort_key(row):
        return row.get('date', '') or ''

    all_hits.sort(key=sort_key)

    index_path = os.path.join(deck, INDEX_NAME)
    with open(index_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=hit_fields, extrasaction='ignore')
        writer.writeheader()
        for row in all_hits:
            writer.writerow(row)

    notes_path = os.path.join(deck, NOTES_NAME)
    if all_notes:
        with open(notes_path, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=note_fields, extrasaction='ignore')
            writer.writeheader()
            for row in all_notes:
                writer.writerow(row)

    manifest = os.path.join(deck, 'deck-zrodla.txt')
    with open(manifest, 'w', encoding='utf-8') as f:
        f.write('Deck złożony z {0} galerii, {1} hitów.\n'.format(len(galleries), len(all_hits)))
        for g in galleries:
            f.write(g + '\n')

    print()
    print('Deck:     {0}'.format(deck))
    print('Galerii:  {0}'.format(len(galleries)))
    print('Hitów:    {0}'.format(len(all_hits)))
    print('Skopiowano JPG: {0}'.format(copied))
    if missing:
        print('Brakujących JPG: {0}'.format(missing), file=sys.stderr)
    print('Panel:    ./uruchom-panel.sh "{0}"'.format(deck))
    return 0 if all_hits else 2


if __name__ == '__main__':
    sys.exit(main())
