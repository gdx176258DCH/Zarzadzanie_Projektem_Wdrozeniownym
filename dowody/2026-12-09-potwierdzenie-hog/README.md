# Dowód: lokalne potwierdzenie HOG (9 grudnia 2026)

Cel: pokazać klientowi, że prototyp licznika uruchamia się lokalnie na filmie zespołu i zapisuje wynik. To nie jest pomiar jakości ani odbiór na Jetson Nano.

## Środowisko

Źródło: `meta-srodowisko.txt`.

| Pozycja | Wartość |
| --- | --- |
| Python | 3.13.7 |
| OpenCV | 4.14.0 |
| numpy | 2.5.5 |
| Platforma | macOS arm64 |
| Katalog modelu YOLO | brak (`models/` nie istnieje) |
| Lokalny HEAD klonu | `a3f54f4` |
| `origin/main` w momencie dowodu | `97f8d7d` (zawiera ROI; lokalny bieg był na kodzie bez tego merge) |

## Kontrola jednostkowa

Polecenie w `LicznikPrzechodniow`:

```bash
.venv/bin/python -m unittest -v
```

Wynik: 9 testów, 0 błędów. Pełny log: `unittest-tracker.txt`.

## Bieg na filmie zespołu

```bash
.venv/bin/python main.py \
  --detector hog \
  --width 640 \
  --no-display \
  --max-frames 45 \
  --source dane/Calle_preciados.ogv \
  --csv wyniki/potwierdzenie-hog-640-2026-12-09.csv
```

| Pozycja | Wartość |
| --- | --- |
| Kod wyjścia | 0 |
| Materiał | `dane/Calle_preciados.ogv` (ok. 18 MB, CC BY-SA) |
| Klatki | 45 (ograniczenie celowe) |
| Rozdzielczość | 640×360 |
| Detektor | HOG + SVM |
| Wiersze CSV | 45 |
| Ostatnia klatka | 8 wykryć, 11 potwierdzonych śladów |
| Plik CSV | `potwierdzenie-hog-640-2026-12-09.csv` |

Komunikat programu na końcu: „Suma potwierdzonych przechodniów (ID): 11”.

## Co ten dowód potwierdza

- środowisko lokalne ładuje zależności i detektor HOG,
- program czyta film zespołu,
- wynik trafia do CSV z metadanymi przebiegu.

## Czego ten dowód nie potwierdza

- czułości, precyzji ani błędu liczby (brak oznaczonych klatek),
- wydajności na Jetson Nano,
- wariantu YOLO (brak modelu ONNX),
- działania funkcji ROI z PR #1 (bieg na lokalnym HEAD bez merge ROI),
- gotowości odbioru u klienta.

## Pliki w tym katalogu

- `README.md` — ten opis
- `meta-srodowisko.txt` — wersje bibliotek i platforma
- `unittest-tracker.txt` — log testów
- `potwierdzenie-hog-640-2026-12-09.csv` — wynik biegu
- `git-refs.txt` — skróty commitów lokalnego HEAD i origin/main
- `wizualizacja/` — zrzuty PNG i film z nakładką HOG (`licznik-hog-demo.mp4`, `licznik-hog-demo-mala.mp4`)
- `komentarze/` — treści komentarzy wysłanych do Jiry

## Jira (9 grudnia 2026)

Do zgłoszeń Sprintu 1 dodano komentarze i załączniki wizualne:

| Zadanie | Załączniki | Komentarz |
| --- | --- | --- |
| SCRUM-10 | 3 PNG, film, CSV, log testów | tak — potwierdzenie środowiska |
| SCRUM-14 | 3 PNG, film, CSV, log testów | tak — bieg na danych zespołu |
| SCRUM-11 | 1 PNG, film | tak — kontekst lokalny, Nano nadal otwarte |
| SCRUM-12 | 1 PNG, film | tak — film użyty, brak 50 oznaczeń |
| SCRUM-16 | brak plików | tak — wpis o aktualizacji stanu w raporcie |

Statusów Gotowe nie zmieniano przy tej wysyłce.
